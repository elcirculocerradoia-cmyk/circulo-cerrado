"""
Manda a Kaggle una lista de imágenes para que las pinte con su GPU, espera y se las trae.

    python kaggle_lanzar.py --prueba                 # las 20 imágenes de prueba + portadas
    python kaggle_lanzar.py --prueba --portadas      # solo los 4 diseños de portada
    python kaggle_lanzar.py --trabajos t.json --salida carpeta/

Necesita (secretos de GitHub): KAGGLE_USERNAME, KAGGLE_KEY y HF_TOKEN.
  - El cuaderno de Kaggle es PRIVADO (is_private) y se llama <usuario>/circulo-pintor.
  - HF_TOKEN va dentro del cuaderno privado (Kaggle no deja poner sus secretos por la API);
    basta un token de Hugging Face de solo lectura.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
NOMBRE = "circulo-pintor"


def morir(m):
    print(f"\nERROR: {m}", file=sys.stderr)
    sys.exit(1)


def kaggle(*args, capturar=True):
    p = subprocess.run(["kaggle", *args], capture_output=capturar, text=True)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def lanzar(trabajos, salida: Path, semilla=1234, espera_max=110 * 60):
    """trabajos: [(nombre.jpg, prompt, ancho, alto), ...]. Deja las imágenes en salida/."""
    usuario = os.environ.get("KAGGLE_USERNAME")
    for v in ("KAGGLE_USERNAME", "KAGGLE_KEY", "HF_TOKEN"):
        if not os.environ.get(v):
            morir(f"Falta {v}.")
    dir_k = Path(tempfile.mkdtemp())
    cabecera = (f"TRABAJOS = {json.dumps(trabajos, ensure_ascii=False)}\n"
                f"SEMILLA = {int(semilla)}\n"
                f"HF_TOKEN = {json.dumps(os.environ['HF_TOKEN'])}\n")
    cuerpo = (AQUI / "kaggle_pintor.py").read_text(encoding="utf-8")
    (dir_k / "pintor.py").write_text(cabecera + cuerpo, encoding="utf-8")
    (dir_k / "kernel-metadata.json").write_text(json.dumps({
        "id": f"{usuario}/{NOMBRE}", "title": NOMBRE, "code_file": "pintor.py",
        "language": "python", "kernel_type": "script", "is_private": "true",
        "enable_gpu": "true", "enable_internet": "true", "machine_shape": "NvidiaTeslaT4",
        "dataset_sources": [], "competition_sources": [], "kernel_sources": [],
    }, indent=1), encoding="utf-8")

    print(f"==> Mandando {len(trabajos)} imágenes a Kaggle ({usuario}/{NOMBRE})", flush=True)
    c, txt = kaggle("kernels", "push", "-p", str(dir_k))
    print("   ", txt.strip().replace(os.environ["HF_TOKEN"], "[token]")[-1500:], flush=True)
    if c != 0:
        morir("Kaggle no ha aceptado el cuaderno.")

    t0 = time.time()
    estado = ""
    time.sleep(30)
    while time.time() - t0 < espera_max:
        c, txt = kaggle("kernels", "status", f"{usuario}/{NOMBRE}")
        estado = txt.strip().lower()
        if "complete" in estado or "error" in estado or "cancel" in estado:
            break
        print(f"    {int(time.time() - t0) // 60} min: {txt.strip()[-60:]}", flush=True)
        time.sleep(60)
    print(f"==> Kaggle ha terminado: {estado[-80:]} ({(time.time() - t0) / 60:.0f} min)", flush=True)

    salida.mkdir(parents=True, exist_ok=True)
    c, txt = kaggle("kernels", "output", f"{usuario}/{NOMBRE}", "-p", str(salida), "-o")
    if c != 0:
        morir(f"No he podido traer lo pintado: {txt[-400:]}")
    inf = salida / "informe.json"
    informe = json.loads(inf.read_text(encoding="utf-8")) if inf.exists() else {}
    if "complete" not in estado:
        morir(f"El cuaderno de Kaggle ha fallado. Informe: {json.dumps(informe, ensure_ascii=False)[:1500]}")
    return informe


# Una portada de ejemplo de cada diseño (28/11), como las escribiría Claude en resumen.json.
PORTADAS_PRUEBA = {
    "retrato": {"diseno": "retrato", "texto": "Sin Vuelta|Atrás",
                "imagen": "a man in his forties with messy curly black hair and a black mustache, "
                          "wearing a wrinkled security guard uniform, holding a thick envelope of cash "
                          "close to his chest"},
    "dos": {"diseno": "dos", "personajes": [
        {"etiqueta": "NIVEL 1", "imagen": "a young man in his twenties with short messy brown hair, "
                                          "wearing a cheap grey hoodie, holding a cardboard delivery box"},
        {"etiqueta": "NIVEL 8", "imagen": "the same man ten years older with short messy brown hair and "
                                          "grey temples, wearing an expensive black suit and a gold watch"}]},
    "tres": {"diseno": "tres", "personajes": [
        {"etiqueta": "EL CHÓFER", "imagen": "a bald man in his fifties with a grey mustache, wearing a "
                                            "black chauffeur cap and jacket"},
        {"etiqueta": "EL DUEÑO", "imagen": "an older man with slicked-back white hair, wearing a navy "
                                           "suit with an open collar and a heavy gold chain"},
        {"etiqueta": "EL CONTABLE", "imagen": "a thin man in his thirties with round glasses and neat "
                                              "black hair, wearing a white shirt and a loose tie"}]},
    "escena": {"diseno": "escena", "texto": "No Contestes",
               "imagen": "first person view of a man's hand resting on a dark wooden table next to a glass "
                         "of whisky with ice under a hanging lamp, his other hand holding a ringing "
                         "smartphone with a green and a red call button"},
}


# Escenas de prueba con el estilo de las referencias del 28/11 (pruebas/referencias/estilo-28-11/).
PERSONAJES_PRUEBA = {
    "tu": "a round-headed stickman, the main character: thick solid black helmet hair with a side fringe",
    "jefe": "a round-headed stickman, the boss: solid black hair combed back, thick black mustache, black suit with white shirt and tie",
    "escolta": "a round-headed stickman, a bodyguard: bald, black sunglasses, black suit with white shirt and tie",
}
ESCENAS_PRUEBA = [
    ("tu", "standing on a street corner at dusk next to a closed shop, looking down at a glowing smartphone in his hands, police cars with flashing lights far behind"),
    ("", "a kitchen table under a hanging lamp at night, a stack of banknotes and a pile of small plastic bags on the table"),
    ("", "a two storey suburban house at night, warm yellow light in the windows, dark blue starry sky"),
    ("tu", "seen from behind, the back of his head is a big solid black hair shape in the foreground on the right, looking at a gas station at orange pink sunset"),
    ("jefe,escolta", "the boss standing in front of an elegant building at night, a bodyguard behind him, warm shop lights"),
    ("tu", "seen from behind, the back of his head is a big solid black hair shape in the foreground on the left, holding a phone, a military truck driving down a foggy street at night"),
    ("tu", "close medium shot looking to the side on an empty street at night, street lamps, a stray dog crossing the road"),
    ("tu", "seen from above the shoulder, holding a glowing smartphone, a police car parked across a dark wet street"),
    ("tu", "sitting alone on the edge of a bed in a dark bedroom, blue moonlight from the window, staring at the floor"),
    ("", "a long dark motel corridor at night with one flickering ceiling light and closed doors"),
    ("tu,jefe", "the boss and the main character sitting face to face at a small table in an empty diner at night, warm lamp light"),
    ("tu", "close medium shot at a kitchen table at dawn, a cup of coffee, a sleeping child's drawing on the fridge behind"),
]


def prueba(solo_portadas=False):
    sys.path.insert(0, str(AQUI))
    from estilo import prompt_de, trabajos_portada
    trabajos = [] if solo_portadas else [
        [f"{i:02d}.jpg", prompt_de(d, PERSONAJES_PRUEBA, [q for q in quien.split(",") if q]), 1024, 576]
        for i, (quien, d) in enumerate(ESCENAS_PRUEBA, 1)]
    for nombre, port in PORTADAS_PRUEBA.items():
        trabajos += [[f"{nombre}__{t[0]}", *t[1:]] for t in trabajos_portada(port)]
    salida = AQUI.parent / "pruebas" / "imagenes-kaggle"
    informe = lanzar(trabajos, salida, espera_max=280 * 60)
    print(json.dumps(informe, indent=1, ensure_ascii=False))
    media = informe.get("s_por_imagen_efectivo")
    if media:
        print(f"==> {media:.1f} s por imagen (con {informe.get('gpus')} GPU) → 150 imágenes ≈ "
              f"{150 * media / 60:.0f} min pintando.")
    montar_portadas(salida)


def montar_portadas(salida):
    """Monta cada portada de ejemplo con portada.py: salida/portadas/<diseño>.jpg."""
    hechas = salida / "portadas"
    hechas.mkdir(parents=True, exist_ok=True)
    for nombre, port in PORTADAS_PRUEBA.items():
        tmp = salida / "portada" / nombre
        (tmp / "imagenes").mkdir(parents=True, exist_ok=True)
        for f in (salida / "imagenes").glob(f"{nombre}__*.jpg"):
            (tmp / "imagenes" / f.name.split("__", 1)[1]).write_bytes(f.read_bytes())
        (tmp / "resumen.json").write_text(json.dumps({"portada": port}, ensure_ascii=False), encoding="utf-8")
        subprocess.run([sys.executable, str(AQUI / "portada.py")], cwd=tmp, check=False)
        if (tmp / "portada.jpg").exists():
            (hechas / f"{nombre}.jpg").write_bytes((tmp / "portada.jpg").read_bytes())


if __name__ == "__main__":
    if "--prueba" in sys.argv:
        prueba(solo_portadas="--portadas" in sys.argv)
    else:
        print(__doc__)
