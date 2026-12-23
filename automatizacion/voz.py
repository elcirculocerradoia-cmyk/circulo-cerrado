"""
Paso 2: la voz del short (inglés, joven, rápida) y el segundo exacto de cada palabra.

    cd CARPETA_DEL_SHORT && python3 .../automatizacion/voz.py

Lee guion.json y deja:
    assets/voz.wav      la narración entera
    palabras.json       [{"w": "In", "t0": 0.12, "t1": 0.30, "beat": 0}, ...]
    tiempos.json        [{"beat": 0, "t0": 0.1, "t1": 3.2}, ...]

Gemini TTS (voz joven y enérgica) lee todo de una vez (~280 palabras); whisper (faster-whisper, CPU)
escucha la voz y da el segundo de cada palabra; se casan con las del guion.
Necesita GEMINI_API_KEY. Opcional: VOZ (Puck), ESTILO, MODELO_VOZ, VELOCIDAD (1.08), WHISPER (small).
"""
import base64, difflib, io, json, os, re, subprocess, sys, time, unicodedata, urllib.error, urllib.request, wave
from pathlib import Path

VOZ = os.environ.get("VOZ", "Puck")
MODELO_VOZ = os.environ.get("MODELO_VOZ", "gemini-3.8-flash-tts")
VELOCIDAD = float(os.environ.get("VELOCIDAD", "1.32"))
TONO = float(os.environ.get("TONO", "1.37"))      # tono y ritmo medidos sobre la grabación de ejemplo (21/12)
ESTILO = os.environ.get("ESTILO", (
    "A young American boy narrating a mysterious, wild story in first person. Clear youthful voice, fast pace, "
    "high energy, short pauses, serious but lively storytelling. Never sound like an announcer."))
COLA = 1.2          # segundos de imagen después de la última palabra


def morir(m):
    print(f"\nERROR: {m}", file=sys.stderr)
    sys.exit(1)


def gemini(texto: str) -> bytes:
    clave = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not clave:
        morir("Falta GEMINI_API_KEY.")
    moderno = MODELO_VOZ.startswith("gemini-3.8-")
    contenido = {"type": "text", "text": texto if moderno else f"Read the following text with this delivery: {ESTILO}\n\n{texto}"}
    if moderno:
        contenido["annotations"] = [{"type": "speech_metadata", "style": ESTILO}]
    cuerpo = json.dumps({
        "model": MODELO_VOZ,
        "input": [{"type": "user_input", "content": [contenido]}],
        "response_format": {"type": "audio", "mime_type": "audio/wav"} if moderno else {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": VOZ}]},
        "store": False,
    }).encode()
    espera = 20
    for intento in range(1, 7):
        req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions", data=cuerpo,
                                     headers={"Content-Type": "application/json", "x-goog-api-key": clave})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                datos = json.load(r)
            break
        except urllib.error.HTTPError as e:
            detalle = e.read().decode(errors="replace")[:500].replace(clave, "[clave]")
            if e.code in (429, 500, 502, 503, 504) and intento < 6:
                print(f"  Gemini {e.code}; reintento {intento} en {espera} s", flush=True)
                time.sleep(espera); espera = min(espera * 2, 180); continue
            morir(f"Gemini TTS HTTP {e.code}: {detalle}")
        except (urllib.error.URLError, TimeoutError) as e:
            if intento < 6:
                print(f"  Gemini sin respuesta ({e}); reintento {intento}", flush=True)
                time.sleep(espera); continue
            morir(f"Gemini no responde: {e}")
    if datos.get("status") != "completed":
        morir(f"Gemini no ha terminado ({datos.get('status')}).")
    audios = [c for s in datos.get("steps", []) if s.get("type") == "model_output"
              for c in s.get("content", []) if c.get("type") == "audio"]
    if len(audios) != 1:
        morir("Gemini no ha devuelto un único audio.")
    b = base64.b64decode(audios[0]["data"])
    tipo = (audios[0].get("mime_type") or "").lower()
    if tipo.startswith("audio/l16"):
        rate = int(re.search(r"rate=(\d+)", tipo).group(1))
        out = io.BytesIO()
        with wave.open(out, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(b)
        b = out.getvalue()
    if b[:4] != b"RIFF":
        morir("Gemini ha devuelto un audio que no es WAV.")
    return b


def normal(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", t)


def escuchar(wav: Path):
    from faster_whisper import WhisperModel
    import numpy as np
    modelo = WhisperModel(os.environ.get("WHISPER", "small"), device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    crudo = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "16000", "pipe:1"],
                           capture_output=True, check=True).stdout
    audio = np.frombuffer(crudo, dtype=np.float32)
    partes, _ = modelo.transcribe(audio, language="en", word_timestamps=True, vad_filter=False, beam_size=1)
    return [(tok, w.start, w.end) for p in partes for w in (p.words or []) for tok in normal(w.word)]


def casar(beats, oidas, duracion):
    """Devuelve la lista de palabras (con tiempos) y los tiempos de cada beat."""
    vis = []                       # palabras visibles del guion
    for bi, b in enumerate(beats):
        for w in b["texto"].split():
            vis.append({"w": w, "beat": bi, "tok": normal(w)})
    guion, dueno = [], []
    for i, v in enumerate(vis):
        for tk in v["tok"]:
            guion.append(tk); dueno.append(i)
    sm = difflib.SequenceMatcher(None, guion, [w[0] for w in oidas], autojunk=False)
    ini = [None] * len(guion); fin = [None] * len(guion)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            ini[a + k] = oidas[b + k][1]; fin[a + k] = oidas[b + k][2]
    conocidos = [i for i, t in enumerate(ini) if t is not None]
    if len(conocidos) < len(guion) * 0.5:
        print(f"  AVISO: whisper solo casa {len(conocidos)}/{len(guion)} palabras; reparto por letras.")
        ini = [None] * len(guion); conocidos = []
    if not conocidos:
        ini[0], fin[0] = 0.15, 0.3
        ini[-1], fin[-1] = duracion - 0.4, duracion - 0.1
        conocidos = [0, len(guion) - 1]
    # rellenar huecos
    if conocidos[0] != 0:
        for i in range(conocidos[0]):
            ini[i] = max(0.05, ini[conocidos[0]] - 0.3 * (conocidos[0] - i))
    for a, b in zip(conocidos, conocidos[1:]):
        for i in range(a + 1, b):
            ini[i] = ini[a] + (ini[b] - ini[a]) * (i - a) / (b - a)
    for i in range(conocidos[-1] + 1, len(guion)):
        ini[i] = ini[conocidos[-1]] + 0.3 * (i - conocidos[-1])
    for i in range(len(guion)):
        if fin[i] is None:
            fin[i] = min(ini[i] + 0.3, ini[i + 1]) if i + 1 < len(guion) else ini[i] + 0.3
    palabras = []
    for i, v in enumerate(vis):
        idx = [k for k, d in enumerate(dueno) if d == i]
        if idx:
            t0, t1 = ini[idx[0]], fin[idx[-1]]
        else:                                    # solo signos («—»): pegada a la anterior
            t0 = palabras[-1]["t1"] if palabras else 0.0; t1 = t0 + 0.05
        if palabras and t0 < palabras[-1]["t0"]:
            t0 = palabras[-1]["t0"]
        palabras.append({"w": v["w"], "t0": round(t0, 3), "t1": round(max(t1, t0 + 0.05), 3), "beat": v["beat"]})
    tiempos = []
    for bi in range(len(beats)):
        ws = [p for p in palabras if p["beat"] == bi]
        tiempos.append({"beat": bi, "t0": ws[0]["t0"], "t1": ws[-1]["t1"]})
    return palabras, tiempos


def main():
    g = json.loads(Path("guion.json").read_text(encoding="utf-8"))
    beats = g["beats"]
    texto = " ".join(b["texto"].strip() for b in beats)
    Path("assets").mkdir(exist_ok=True)
    t0 = time.time()
    clon = os.environ.get("CLON_PYTHON")          # Python con chatterbox-tts: usa la voz clonada
    if clon:
        print(f"==> Voz clonada (Chatterbox): {len(texto.split())} palabras", flush=True)
        if subprocess.run([clon, str(Path(__file__).with_name("clonar.py"))]).returncode:
            morir("falló la voz clonada")
        tono, velocidad = 1.0, float(os.environ.get("VELOCIDAD_CLON", "1.08"))   # mismo tono, un poco más rápida
    else:
        print(f"==> Voz con Gemini ({MODELO_VOZ}, voz {VOZ}): {len(texto.split())} palabras", flush=True)
        Path("assets/voz-original.wav").write_bytes(gemini(texto))
        tono, velocidad = TONO, VELOCIDAD
    # velocidad + cola de silencio; así la voz es rápida y nunca acaba cortada
    filtro = (f"aresample=24000,asetrate={round(24000 * tono)},aresample=24000,"
              f"atempo={velocidad / tono:.4f},apad=pad_dur={COLA}")
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "assets/voz-original.wav", "-af", filtro, "-ar", "24000", "-ac", "1", "assets/voz.wav"],
                       capture_output=True)
    if p.returncode:
        morir(f"ffmpeg: {p.stderr.decode()[:300]}")
    with wave.open("assets/voz.wav") as w:
        duracion = w.getnframes() / w.getframerate()
    print(f"  voz lista: {duracion:.1f} s ({time.time() - t0:.0f} s)", flush=True)
    if not (18 <= duracion <= 130):
        morir(f"La voz dura {duracion:.0f} s y un short tiene que durar entre 18 y 130 s.")
    print("==> whisper escucha para poner tiempos a cada palabra", flush=True)
    oidas = escuchar(Path("assets/voz.wav"))
    palabras, tiempos = casar(beats, oidas, duracion)
    Path("palabras.json").write_text(json.dumps(palabras, indent=1), encoding="utf-8")
    Path("tiempos.json").write_text(json.dumps({"duracion": round(duracion, 3), "beats": tiempos}, indent=1), encoding="utf-8")
    print(f"  {len(oidas)} palabras oídas, {len(palabras)} del guion. tiempos.json listo")


if __name__ == "__main__":
    main()
