"""
Comprueba guion.json de un short «In this town».   python comprobar_guion.py CARPETA
Sale con 0 y dice «TODO BIEN» si se puede seguir; si no, sale con 1 y dice qué arreglar.
"""
import json
import re
import sys
from pathlib import Path

PALABRAS_MIN, PALABRAS_MAX = 100, 140
PROHIBIDO = re.compile(r"(?i)\b(roblox|oof|robux|minecraft|youtube|tiktok)\b")


def comprobar(carpeta: Path):
    f = []
    try:
        g = json.loads((carpeta / "guion.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return ["Falta guion.json."]
    except json.JSONDecodeError as x:
        return [f"guion.json no es JSON válido: {x}"]
    for k in ("titulo", "descripcion", "regla"):
        if not (g.get(k) or "").strip():
            f.append(f"Falta '{k}'.")
    if len(g.get("titulo") or "") > 90:
        f.append("El título pasa de 90 caracteres.")
    tags = g.get("hashtags") or []
    if not (3 <= len(tags) <= 5) or "#shorts" not in [t.lower() for t in tags]:
        f.append("'hashtags': de 3 a 5, y tiene que estar #shorts.")
    frases = [(b.get("texto") or "").strip() for b in g.get("beats") or []]
    if not frases or not all(frases):
        return f + ["'beats' tiene que ser una lista de frases con 'texto'."]
    total = sum(len(t.split()) for t in frases)
    if not (PALABRAS_MIN <= total <= PALABRAS_MAX):
        f.append(f"Son {total} palabras y tienen que ser de {PALABRAS_MIN} a {PALABRAS_MAX}.")
    if not frases[0].lower().startswith("in this town,"):
        f.append("La primera frase tiene que empezar por «In this town, …».")
    if any(PROHIBIDO.search(t) for t in frases):
        f.append("Hay una palabra prohibida (marca o juego).")
    if not f:
        (carpeta / "script.txt").write_text("\n".join(frases) + "\n", encoding="utf-8")
        print(f"TODO BIEN · {total} palabras · {len(frases)} frases")
    return f


if __name__ == "__main__":
    fallos = comprobar(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
    if fallos:
        print("ARREGLA ESTO:")
        for x in fallos:
            print(" -", x)
        sys.exit(1)
