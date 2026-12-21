"""
Paso 3 (motor 3D de bloques): convierte guion.json + palabras.json en un proyecto del motor (motor3d):
script.txt, voice.wav, timings.json y storyboard.json.

    python3 automatizacion/convertir.py CARPETA_DEL_SHORT

Cada beat del guion pasa a ser UN plano del storyboard que empieza en su primera palabra; el motor lo trocea solo en
subplanos de ~1,4 s con otro ángulo (así hay un corte cada 1-2 s). Es determinista: mismo guion, mismos planos.
"""
import json
import shutil
import sys
from pathlib import Path

SET_DE = {"calle": "street", "plaza": "street", "fuente": "street", "ayuntamiento": "street", "tienda": "shop", "casa": "room"}
FRAME = {"cara": "close", "medio": "medium", "general": "wide", "aereo": "wide", "bajo": "full", "hombro": "ots", "objeto": "insert"}
ANGULOS = [-28, 22, -16, 32, -36, 14, 26, -22]
MOOD = "day"       # decisión de Rubén (21/12): nada de noche


CARA_DE = {"normal": "neutral", "feliz": "smile", "risa": "grin", "susto": "shock", "sorpresa": "o", "pena": "sad",
           "orgullo": "smile", "enfado": "angry", "duda": "worried", "guino": "sly"}
POSE_DE = {"idle": "idle", "hablar": "talk", "caminar": "walk", "correr": "run", "saludo": "wave", "senalar": "point",
           "susto": "recoil", "manos_cabeza": "recoil", "cruzados": "think", "orgullo": "pop", "celebrar": "cheer",
           "llorar": "cry", "encoger": "shrug"}


def posiciones(n):
    return {1: [(0.0, 0.5)], 2: [(-0.95, 0.4), (0.95, 0.4)], 3: [(-1.7, 0.45), (0.0, 0.75), (1.7, 0.45)]}[n]


def main(carpeta: Path):
    g = json.loads((carpeta / "guion.json").read_text(encoding="utf-8"))
    pal = json.loads((carpeta / "palabras.json").read_text(encoding="utf-8"))
    dur = json.loads((carpeta / "tiempos.json").read_text(encoding="utf-8"))["duracion"]
    beats = g["beats"]
    (carpeta / "script.txt").write_text("\n".join(b["texto"].strip() for b in beats) + "\n", encoding="utf-8")
    shutil.copyfile(carpeta / "assets" / "voz.wav", carpeta / "voice.wav")
    (carpeta / "timings.json").write_text(json.dumps([{"w": p["w"], "s": p["t0"], "e": p["t1"]} for p in pal]), encoding="utf-8")
    primera, ultima, k = {}, {}, 0
    for i, b in enumerate(beats):
        n = len(b["texto"].split())
        primera[i], ultima[i], k = k, k + n - 1, k + n
    fin_voz = pal[-1]["t1"]

    todos = []
    for b in beats:
        for pid in (b.get("personajes") or {}):
            if pid not in todos:
                todos.append(pid)
    cast = {pid: {"look": pid, "at": [0, 0.5], "face": "cam"} for pid in todos}
    shots, previo_set = [], None
    sticky_prop = None
    for i, b in enumerate(beats):
        pers = b.get("personajes") or {}
        ids = list(pers)
        sset = "street" if b.get("plano") == "objeto" else SET_DE[b["lugar"]]
        plano = b.get("plano", "medio")
        w0, w1 = primera[i], ultima[i]
        foco = b.get("foco") or b.get("habla") or (ids[0] if ids else None)
        sh = {"w": w0, "mood": MOOD, "set": sset, "cast": ids, "angle": ANGULOS[i % len(ANGULOS)],
              "height": "eye", "do": []}
        if sset == "street" and b.get("cartel"):
            sh["set_args"] = {"sign": b["cartel"].strip()}
        elif previo_set == "street" and sset == "street" and sticky_prop:
            pass
        fr = FRAME.get(plano, "medium")
        if fr == "ots" and len(ids) < 2:
            fr = "two" if len(ids) == 2 else "medium"
        if fr == "wide" and plano == "aereo":
            sh["height"] = "high"
        if plano == "bajo":
            sh["height"] = "low"
        if fr == "insert":
            if ids:
                sh["frame"], sh["on"] = "medium", foco
            else:
                sh["frame"], sh["at"] = "insert", [-1.8, 1.25, -2.9]
        else:
            sh["frame"] = fr
            if fr in ("ots",):
                a = foco; o = next(x for x in ids if x != a)
                sh["on"] = [o, a]
            elif len(ids) >= 2 and fr in ("two",):
                sh["on"] = ids
            elif ids:
                sh["on"] = foco
            if len(ids) >= 2 and fr == "medium":
                sh["frame"], sh["on"] = "two", ids
        pos = posiciones(len(ids)) if ids else []
        for j, pid in enumerate(ids):
            d = pers[pid] or {}
            x, z = pos[j]
            otro = ids[(j + 1) % len(ids)] if len(ids) > 1 else "cam"
            act = POSE_DE.get(d.get("pose", "idle"), "idle")
            cara = CARA_DE.get(d.get("cara", "normal"), "neutral")
            ev = {"w": w0, "who": pid, "act": "teleport", "to": [x, z], "face": otro, "expr": cara}
            if len(ids) > 1 and j == len(ids) // 2 and len(ids) == 3:
                ev["face"] = "cam"
            sh["do"].append(ev)
            if act in ("walk", "run"):
                sh["do"][-1]["to"] = [x, z - 3.4]
                sh["do"].append({"w": w0, "who": pid, "act": act, "to": [x, z], "expr": cara})
            elif act not in ("idle", "stand"):
                sh["do"].append({"w": w0, "who": pid, "act": act, "expr": cara})
            if b.get("habla") == pid:
                sh["do"].append({"w": w0, "who": pid, "say": [w0, w1], "expr": cara if cara not in ("neutral",) else "talk"})
            elif pid == foco and act in ("idle", "stand", "talk") and not b.get("habla"):
                sh["do"].append({"w": w0, "who": pid, "look": "cam"})
        previo_set = sset
        shots.append(sh)
    sb = {"title": g["titulo"], "hook": g["gancho"], "set": shots[0]["set"], "mood": MOOD, "cast": cast,
          "shots": shots, "end_pad": round(max(0.3, dur - fin_voz), 2)}
    (carpeta / "storyboard.json").write_text(json.dumps(sb, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"==> storyboard: {len(shots)} planos, {len(cast)} personajes, end_pad {sb['end_pad']} s")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "."))
