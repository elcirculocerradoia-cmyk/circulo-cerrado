"""
Paso 5: el sonido. Sintetiza (sin descargar nada) la música suave y los whoosh de cada corte,
y lo mezcla con la voz: música con ducking (baja cuando habla la voz) y audio igualado a -14 LUFS.

    cd CARPETA_DEL_SHORT && python3 .../automatizacion/sonido.py

Necesita assets/voz.wav y cortes.json; deja assets/mezcla.wav.
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 44100


def leer_duracion(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def escribir(p, x):
    x = np.clip(x, -1, 1)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.stack([x, x], 1) * 32767).astype("<i2").tobytes())


def whoosh(rng, largo=0.42, brillo=1.0):
    n = int(SR * largo)
    ruido = rng.standard_normal(n)
    t = np.linspace(0, 1, n)
    env = np.sin(np.pi * t) ** 1.6
    # filtro paso-banda barrido: se hace por trozos con media móvil de ancho variable
    out = np.zeros(n)
    cs = np.cumsum(np.concatenate([[0], ruido]))
    for i in range(n):
        w = int(6 + 70 * (1 - t[i]) / brillo)            # el sonido pasa de agudo a grave
        a, b = max(0, i - w), min(n, i + w)
        out[i] = (cs[b] - cs[a]) / (b - a)
    hp = ruido - out * 0.0
    x = (ruido * 0.35 + out * 6.0 * (1 - t)) * env
    return x / (np.abs(x).max() + 1e-9) * 0.5


def golpe(rng):
    n = int(SR * 0.7)
    t = np.arange(n) / SR
    f = 120 * np.exp(-t * 6) + 40
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) + rng.standard_normal(n) * np.exp(-t * 30) * 0.4
    return x / np.abs(x).max() * 0.7


def musica(dur, rng):
    """Ambiente de misterio, tranquilo: colchón grave en la menor que respira despacio, un pulso muy bajo
    y alguna campanita suelta. Sin arpegios alegres ni ritmo de baile (Rubén, 21/12)."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    acordes = [[45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59], [40, 47, 52, 55]]   # Am · F · G(sus) · Em
    comp = 8.0                                                                           # 8 s por acorde
    x = np.zeros(n)
    for i in range(int(dur / comp) + 2):
        a0, b0 = int(i * comp * SR), min(n, int((i + 1) * comp * SR))
        if a0 >= n:
            break
        tt = np.arange(b0 - a0) / SR
        env = np.minimum(1, tt / 2.5) * np.minimum(1, (comp - tt) / 2.5)
        for k, nota in enumerate(acordes[i % 4]):
            f = 440 * 2 ** ((nota - 69) / 12)
            vib = 1 + 0.002 * np.sin(2 * np.pi * (0.18 + 0.03 * k) * tt)
            x[a0:b0] += (np.sin(2 * np.pi * f * vib * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)) * env * (0.17 if k == 0 else 0.1)
    # latido muy suave, uno cada 2 s
    for k in range(int(dur / 2.0) + 1):
        ta = int(k * 2.0 * SR)
        if ta >= n:
            break
        m = min(int(0.5 * SR), n - ta)
        tt = np.arange(m) / SR
        x[ta:ta + m] += np.sin(2 * np.pi * 48 * tt) * np.exp(-tt * 7) * 0.12
    # campanita lejana, de vez en cuando
    escala = [69, 72, 76, 79, 81]
    for k in range(int(dur / 6.0)):
        ta = int((k * 6.0 + 2.5 + rng.random() * 2) * SR)
        if ta >= n:
            break
        f = 440 * 2 ** ((escala[int(rng.integers(0, len(escala)))] - 69) / 12)
        m = min(int(2.5 * SR), n - ta)
        tt = np.arange(m) / SR
        x[ta:ta + m] += (np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(2 * np.pi * 2.76 * f * tt)) * np.exp(-tt * 1.8) * 0.05
    fade = np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 2.0)
    return x * fade / np.abs(x).max() * 0.8


def main():
    A = Path("assets")
    voz = A / "voz.wav"
    dur = leer_duracion(voz)
    cortes = json.loads(Path("cortes.json").read_text(encoding="utf-8"))
    rng = np.random.default_rng(7)
    escribir(A / "musica.wav", musica(dur, rng))
    sfx = np.zeros(int(SR * dur) + SR)
    for c in cortes:
        s = golpe(rng) if c["tipo"] == "golpe" else whoosh(rng, 0.34 + 0.1 * rng.random())
        a = max(0, int((c["t"] - (0.05 if c["tipo"] == "whoosh" else 0)) * SR))
        sfx[a:a + len(s)] += s[: len(sfx) - a] * (0.55 if c["tipo"] == "whoosh" else 0.8)
    escribir(A / "sfx.wav", sfx[: int(SR * dur)])
    # mezcla: voz fuerte, música a -20 dB que baja más cuando habla la voz (sidechain), whoosh por encima de la música
    filtro = (
        "[0:a]aresample=44100,highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,volume=1.0,asplit=2[vz][vsc];"
        "[1:a]volume=0.22[mu];"
        "[mu][vsc]sidechaincompress=threshold=0.03:ratio=9:attack=15:release=350[mud];"
        "[2:a]volume=0.5[fx];"
        "[vz][mud][fx]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=9[o]"
    )
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(voz), "-i", str(A / "musica.wav"), "-i", str(A / "sfx.wav"),
                        "-filter_complex", filtro, "-map", "[o]", "-ar", "48000", "-ac", "2", str(A / "mezcla.wav")], capture_output=True)
    if p.returncode:
        print("ERROR ffmpeg:", p.stderr.decode()[-600:], file=sys.stderr)
        sys.exit(1)
    print(f"==> mezcla lista: assets/mezcla.wav ({dur:.1f} s)")


if __name__ == "__main__":
    main()
