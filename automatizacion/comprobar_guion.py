"""
Comprueba guion.json de un short «In this town».   python3 comprobar_guion.py CARPETA
Sale con 0 y dice «TODO BIEN» si se puede seguir; si no, sale con 1 y dice qué arreglar.
"""
import json
import re
import sys
from pathlib import Path

PALABRAS_MIN, PALABRAS_MAX = 150, 250
BEATS_MIN, BEATS_MAX = 20, 60
BEAT_MIN, BEAT_MAX = 3, 14
PERSONAJES = {"milo", "zoe", "mayor", "gran", "poli", "nene"}
LUGARES = {"plaza", "fuente", "ayuntamiento", "calle", "tienda", "casa"}
CARAS = {"normal", "feliz", "risa", "susto", "sorpresa", "pena", "orgullo", "enfado", "duda", "guino"}
POSES = {"idle", "hablar", "caminar", "correr", "saludo", "senalar", "susto", "manos_cabeza", "cruzados", "orgullo",
         "celebrar", "llorar", "encoger"}
PLANOS = {"cara", "medio", "general", "aereo", "bajo", "hombro", "objeto"}
PROHIBIDO = re.compile(r"(?i)roblox|oof|robux|minecraft|youtube|tiktok")


def palabras(t):
    return len(re.findall(r"\S+", t))


def comprobar(carpeta: Path):
    f = []
    try:
        g = json.loads((carpeta / "guion.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return ["Falta guion.json."]
    except json.JSONDecodeError as x:
        return [f"guion.json no es JSON válido: {x}"]
    b = g.get("beats") or []
    gancho = re.sub(r"\*", "", g.get("gancho") or "").strip()
    if not gancho or palabras(gancho) > 5:
        f.append("'gancho' es obligatorio y de 1 a 5 palabras (texto grande del segundo 0).")
    for k in ("titulo", "descripcion"):
        if not (g.get(k) or "").strip():
            f.append(f"Falta '{k}'.")
    if len(g.get("titulo") or "") > 90:
        f.append("El título pasa de 90 caracteres.")
    tags = g.get("hashtags") or []
    if not (3 <= len(tags) <= 5) or "#shorts" not in [t.lower() for t in tags]:
        f.append("'hashtags': de 3 a 5, y tiene que estar #shorts.")
    if not (BEATS_MIN <= len(b) <= BEATS_MAX):
        f.append(f"Hay {len(b)} beats y tienen que ser entre {BEATS_MIN} y {BEATS_MAX}.")
    total = 0
    lugares, previo, milo = set(), None, 0
    for i, s in enumerate(b, 1):
        t = (s.get("texto") or "").strip()
        n = palabras(t)
        total += n
        if not (BEAT_MIN <= n <= BEAT_MAX):
            f.append(f"Beat {i}: {n} palabras (de {BEAT_MIN} a {BEAT_MAX}).")
        if PROHIBIDO.search(t):
            f.append(f"Beat {i}: palabra prohibida.")
        if s.get("lugar") not in LUGARES:
            f.append(f"Beat {i}: 'lugar' tiene que ser uno de {sorted(LUGARES)}.")
        lugares.add(s.get("lugar"))
        if not isinstance(s.get("noche"), bool):
            f.append(f"Beat {i}: falta 'noche' (true/false).")
        pl = s.get("plano")
        if pl not in PLANOS:
            f.append(f"Beat {i}: 'plano' tiene que ser uno de {sorted(PLANOS)}.")
        if pl == previo and pl != "cara":
            f.append(f"Beat {i}: mismo plano '{pl}' que el beat anterior.")
        previo = pl
        pers = s.get("personajes") or {}
        if pl == "objeto":
            if not (s.get("cartel") or "").strip() or palabras(s["cartel"]) > 6:
                f.append(f"Beat {i}: el plano 'objeto' necesita 'cartel' de ≤ 6 palabras.")
        elif not pers:
            f.append(f"Beat {i}: sin personajes (solo el plano 'objeto' puede ir sin ellos).")
        if len(pers) > 3:
            f.append(f"Beat {i}: máximo 3 personajes.")
        for k, d in pers.items():
            if k not in PERSONAJES:
                f.append(f"Beat {i}: personaje '{k}' no existe ({sorted(PERSONAJES)}).")
            if (d or {}).get("cara", "normal") not in CARAS:
                f.append(f"Beat {i}: cara '{(d or {}).get('cara')}' no vale ({sorted(CARAS)}).")
            if (d or {}).get("pose", "idle") not in POSES:
                f.append(f"Beat {i}: pose '{(d or {}).get('pose')}' no vale ({sorted(POSES)}).")
        if "milo" in pers:
            milo += 1
        for campo in ("habla", "foco"):
            if s.get(campo) and s[campo] not in pers:
                f.append(f"Beat {i}: '{campo}' = {s[campo]} no sale en ese beat.")
    if b and not (b[0].get("texto") or "").strip().lower().startswith("in this town,"):
        f.append("La primera frase tiene que empezar por «In this town, …».")
    if not (PALABRAS_MIN <= total <= PALABRAS_MAX):
        f.append(f"Son {total} palabras de voz y tienen que ser de {PALABRAS_MIN} a {PALABRAS_MAX}.")
    if b and milo < len(b) * 0.6:
        f.append("Milo tiene que salir en al menos el 60 % de los beats.")
    if len(lugares - {None}) < 3:
        f.append("Cambia de lugar al menos 3 veces.")
    caras = {(d or {}).get("cara") for s in b for d in (s.get("personajes") or {}).values()}
    if len(caras - {None}) < 5:
        f.append("Usa al menos 5 caras distintas (la cara cuenta el chiste).")
    if not f:
        (carpeta / "guion.txt").write_text("\n".join(s["texto"].strip() for s in b) + "\n", encoding="utf-8")
        print(f"TODO BIEN · {total} palabras · {len(b)} beats · lugares: {sorted(lugares)}")
    return f


if __name__ == "__main__":
    carpeta = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    fallos = comprobar(carpeta)
    if fallos:
        print("ARREGLA ESTO:")
        for x in fallos:
            print(" -", x)
        sys.exit(1)
