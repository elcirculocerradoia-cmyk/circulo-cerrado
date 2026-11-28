"""
La reseña de los domingos: saca de YouTube los datos de la semana, Claude escribe una reseña
OBJETIVA con ellos y se manda por Gmail (petición de Rubén, 28/11).

    python3 semana.py                 # todo: datos → reseña → correo
    python3 semana.py --sin-correo    # deja datos.json y resena.md en ./semana/, sin mandar nada

Necesita:
  - YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN con permiso de LECTURA (youtube.readonly
    y yt-analytics.readonly, además del de subir). Mira autorizar.mjs.
  - CLAUDE_CODE_OAUTH_TOKEN (la reseña la escribe Claude, con Sonnet).
  - GMAIL_CORREO y GMAIL_CLAVE_APP (una «contraseña de aplicación» de Google, no la normal).

El repositorio es PÚBLICO: aquí no se imprime ningún dato del canal, solo pasos y avisos.
"""

import datetime as dt
import json
import os
import smtplib
import subprocess
import sys
import urllib.parse
import urllib.request
from email.message import EmailMessage
from pathlib import Path

AQUI = Path(__file__).resolve().parent
MADRID = dt.timezone(dt.timedelta(hours=1))   # solo para poner fechas; la hora exacta da igual
CARPETA = Path("semana")


def morir(m):
    print(f"\nERROR: {m}", file=sys.stderr)
    sys.exit(1)


# ── Google ───────────────────────────────────────────────────────────────────

def token():
    datos = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    try:
        with urllib.request.urlopen("https://oauth2.googleapis.com/token", datos, timeout=30) as r:
            return json.load(r)["access_token"]
    except urllib.error.HTTPError as e:
        morir(f"Google no deja entrar ({e.code}). Si es invalid_grant, el permiso ha caducado: "
              "hay que repetir autorizar.mjs.")


def pedir(url, params, tk):
    q = url + "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
    req = urllib.request.Request(q, headers={"Authorization": f"Bearer {tk}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode(errors="replace")
        return {"_error": e.code, "_detalle": cuerpo[:300]}


def analitica(tk, inicio, fin, metricas, **extra):
    return pedir("https://youtubeanalytics.googleapis.com/v2/reports",
                 {"ids": "channel==MINE", "startDate": inicio, "endDate": fin,
                  "metrics": metricas, **extra}, tk)


def filas(resp):
    """Respuesta de Analytics → lista de dicts {columna: valor}."""
    if "_error" in resp:
        return None
    cols = [c["name"] for c in resp.get("columnHeaders", [])]
    return [dict(zip(cols, f)) for f in resp.get("rows", []) or []]


def duracion_s(iso):
    """PT12M34S → 754."""
    s, num = 0, ""
    for c in iso.replace("PT", ""):
        if c.isdigit():
            num += c
        else:
            s += int(num or 0) * {"H": 3600, "M": 60, "S": 1}.get(c, 0)
            num = ""
    return s


# ── Los datos ────────────────────────────────────────────────────────────────

def recoger():
    tk = token()
    hoy = dt.date.today()
    fin = hoy - dt.timedelta(days=1)                 # ayer: el día de hoy aún no tiene datos
    inicio = fin - dt.timedelta(days=6)
    ant_fin, ant_inicio = inicio - dt.timedelta(days=1), inicio - dt.timedelta(days=7)
    d = {"semana": {"inicio": str(inicio), "fin": str(fin)},
         "semana_anterior": {"inicio": str(ant_inicio), "fin": str(ant_fin)},
         "avisos": ["YouTube Analytics va con 1-3 días de retraso: los datos de los últimos días "
                    "de la semana pueden estar incompletos."]}

    canal = pedir("https://www.googleapis.com/youtube/v3/channels",
                  {"part": "statistics,contentDetails", "mine": "true"}, tk)
    if "_error" in canal or not canal.get("items"):
        morir("No he podido leer el canal. ¿Tiene el permiso youtube.readonly?")
    c = canal["items"][0]
    d["canal_total"] = {k: int(v) for k, v in c["statistics"].items() if v.isdigit()}
    subidas = c["contentDetails"]["relatedPlaylists"]["uploads"]

    # Los últimos vídeos del canal (los de esta semana y algunos de antes, para comparar).
    lista = pedir("https://www.googleapis.com/youtube/v3/playlistItems",
                  {"part": "contentDetails", "playlistId": subidas, "maxResults": 30}, tk)
    ids = [x["contentDetails"]["videoId"] for x in lista.get("items", [])]
    videos = {}
    if ids:
        info = pedir("https://www.googleapis.com/youtube/v3/videos",
                     {"part": "snippet,statistics,contentDetails,status", "id": ",".join(ids)}, tk)
        for v in info.get("items", []):
            pub = v["status"].get("publishAt") or v["snippet"]["publishedAt"]
            if v["status"].get("privacyStatus") != "public":
                continue                              # los programados aún no han salido
            videos[v["id"]] = {
                "titulo": v["snippet"]["title"], "publicado": pub[:16].replace("T", " ") + " UTC",
                "duracion_s": duracion_s(v["contentDetails"]["duration"]),
                "total": {k: int(x) for k, x in v["statistics"].items() if x.isdigit()},
            }

    # Por vídeo, en lo que va desde que salió (Analytics no deja menos de un día).
    desde = min([v["publicado"][:10] for v in videos.values()] or [str(inicio)])
    metricas = ("views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,"
                "likes,dislikes,comments,shares,subscribersGained,subscribersLost")
    por_video = filas(analitica(tk, desde, str(fin), metricas, dimensions="video",
                                filters="video==" + ",".join(videos), sort="-views",
                                maxResults=50)) if videos else []
    for f in por_video or []:
        if f["video"] in videos:
            videos[f["video"]]["analitica"] = {k: v for k, v in f.items() if k != "video"}

    # Impresiones y CTR de la miniatura (si la API los da; no siempre los da).
    imp = filas(analitica(tk, desde, str(fin), "videoThumbnailImpressions,videoThumbnailImpressionsClickRate",
                          dimensions="video", filters="video==" + ",".join(videos),
                          sort="-videoThumbnailImpressions", maxResults=50)) if videos else None
    if imp is None:
        d["avisos"].append("La API no ha dado impresiones ni CTR de las miniaturas: no se pueden valorar.")
    for f in imp or []:
        if f["video"] in videos:
            videos[f["video"]]["miniatura"] = {k: v for k, v in f.items() if k != "video"}

    # Curva de retención de cada vídeo: % de gente que sigue viendo en cada punto.
    for vid, v in videos.items():
        curva = filas(analitica(tk, desde, str(fin), "audienceWatchRatio,relativeRetentionPerformance",
                                dimensions="elapsedVideoTimeRatio", filters=f"video=={vid}"))
        if not curva:
            continue
        dur = v["duracion_s"] or 1
        puntos = {}
        for etiqueta, seg in (("a_los_15s", 15), ("a_los_30s", 30), ("al_minuto", 60)):
            r = min(1.0, seg / dur)
            cerca = min(curva, key=lambda f: abs(f["elapsedVideoTimeRatio"] - r))
            puntos[etiqueta] = round(cerca["audienceWatchRatio"] * 100, 1)
        for pct in (25, 50, 75, 100):
            cerca = min(curva, key=lambda f: abs(f["elapsedVideoTimeRatio"] - pct / 100))
            puntos[f"al_{pct}%"] = round(cerca["audienceWatchRatio"] * 100, 1)
        # Dónde se va más gente de golpe (la mayor caída entre dos puntos seguidos).
        caidas = [(curva[i]["audienceWatchRatio"] - curva[i + 1]["audienceWatchRatio"],
                   curva[i + 1]["elapsedVideoTimeRatio"]) for i in range(len(curva) - 1)]
        if caidas:
            peor = max(caidas)
            puntos["mayor_caida"] = {"puntos_perdidos": round(peor[0] * 100, 1),
                                     "segundo": round(peor[1] * dur)}
        v["retencion_%"] = puntos
        v["retencion_relativa_media"] = round(
            sum(f.get("relativeRetentionPerformance") or 0 for f in curva) / len(curva), 2)

    # El canal entero: esta semana contra la anterior.
    tot = "views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost"
    for clave, (a, b) in {"esta_semana": (inicio, fin), "anterior": (ant_inicio, ant_fin)}.items():
        f = filas(analitica(tk, str(a), str(b), tot))
        d.setdefault("canal_semana", {})[clave] = (f or [{}])[0]

    # De dónde vienen las visitas y desde qué aparato.
    for clave, dim in {"fuentes_de_trafico": "insightTrafficSourceType", "aparatos": "deviceType"}.items():
        d[clave] = filas(analitica(tk, str(inicio), str(fin), "views,estimatedMinutesWatched",
                                   dimensions=dim, sort="-views"))
    d["busquedas"] = filas(analitica(tk, str(inicio), str(fin), "views", dimensions="insightTrafficSourceDetail",
                                     filters="insightTrafficSourceType==YT_SEARCH", sort="-views", maxResults=10))
    d["paises"] = filas(analitica(tk, str(inicio), str(fin), "views", dimensions="country", sort="-views",
                                  maxResults=5))
    d["edad_y_sexo"] = filas(analitica(tk, str(inicio), str(fin), "viewerPercentage",
                                       dimensions="ageGroup,gender"))

    d["videos"] = videos
    # Qué tema y qué portada llevaba cada día (del historial, si está abierto).
    hist = AQUI / "canales" / "circulo-cerrado-historial.md"
    if hist.exists():
        d["historial_ultimas_lineas"] = hist.read_text(encoding="utf-8").strip().splitlines()[-14:]
    return d


# ── La reseña ────────────────────────────────────────────────────────────────

ENCARGO = """Eres el analista del canal de YouTube «Círculo Cerrado» (vídeos de 12-15 minutos, de tú,
sobre «cómo es ser…» trabajos y mundos reales; antes del 29/11 eran historias de ficción). Escribe
la reseña de la semana para Rubén, el dueño, en español de España, a partir SOLO de los datos de
`datos.json` (en esta carpeta).

Reglas, por orden de importancia:
1. **Completamente objetivo.** Solo lo que dicen los números. Nada de ánimos, ni de «vas por buen
   camino», ni de suavizar lo malo. Si algo va mal, se dice tal cual.
2. **Sin inventar.** Cada cifra que pongas tiene que estar en datos.json. Si un dato falta o
   viene con error, dilo («la API no da el CTR») y no lo supongas.
3. **Separa los hechos de las hipótesis.** Una causa posible se escribe como hipótesis («puede
   que…», «para saberlo habría que…»), nunca como un hecho.
4. **Di cuándo hay pocos datos.** Con menos de unas 1.000 visitas por vídeo las diferencias entre
   vídeos no son fiables: dilo y no saques conclusiones fuertes. Recuerda el retraso de 1-3 días.
5. **Compara** con la semana anterior (canal_semana) y entre los vídeos de la semana.

Estructura (Markdown sencillo, que se lee en el móvil; máximo unas 600 palabras):
- **Resumen en tres líneas:** cómo ha ido la semana, con las cifras clave.
- **Las cifras:** visitas, horas vistas, suscriptores ganados y perdidos, y su cambio frente a la
  semana anterior (en % cuando se pueda).
- **Vídeo a vídeo:** una línea o dos por vídeo publicado: visitas, duración media vista y % del
  vídeo, retención a los 30 s y al 50 %, dónde se va más gente, CTR si lo hay.
- **Lo que mejor y lo peor funcionó**, con los números que lo demuestran.
- **De dónde viene la gente:** fuentes de tráfico, búsquedas, aparatos, países, edad.
- **Tres cosas concretas para probar la semana que viene**, cada una sacada de un dato de esta
  semana (y di cuál).

Escribe la reseña en `resena.md` con la herramienta Write y termina. No hagas nada más.
"""


def resena():
    (CARPETA / "encargo.md").write_text(ENCARGO, encoding="utf-8")
    r = subprocess.run(["claude", "-p", "--model", os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5"),
                        "--allowedTools", "Read,Write", "--max-turns", "15",
                        "Lee encargo.md y haz exactamente lo que pide."],
                       cwd=CARPETA, capture_output=True, text=True, timeout=1200)
    (CARPETA / "claude.log").write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
    if not (CARPETA / "resena.md").exists():
        morir("Claude no ha escrito la reseña (mira semana/claude.log, que va cifrado).")


def mandar(datos):
    correo, clave = os.environ.get("GMAIL_CORREO"), os.environ.get("GMAIL_CLAVE_APP")
    if not correo or not clave:
        morir("Faltan GMAIL_CORREO y GMAIL_CLAVE_APP.")
    m = EmailMessage()
    s = datos["semana"]
    m["Subject"] = f"Círculo Cerrado · reseña de la semana {s['inicio']} → {s['fin']}"
    m["From"], m["To"] = correo, correo
    m.set_content((CARPETA / "resena.md").read_text(encoding="utf-8"))
    m.add_attachment(json.dumps(datos, indent=1, ensure_ascii=False).encode(), maintype="application",
                     subtype="json", filename="datos-de-la-semana.json")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=60) as srv:
        srv.login(correo, clave.replace(" ", ""))
        srv.send_message(m)


def main():
    CARPETA.mkdir(exist_ok=True)
    print("==> Sacando los datos de la semana de YouTube", flush=True)
    datos = recoger()
    (CARPETA / "datos.json").write_text(json.dumps(datos, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"==> {len(datos['videos'])} vídeos públicos analizados", flush=True)
    print("==> Claude escribe la reseña", flush=True)
    resena()
    if "--sin-correo" in sys.argv:
        print("==> Reseña hecha (sin mandar).")
        return
    print("==> Mandando el correo", flush=True)
    mandar(datos)
    print("==> Correo mandado.")


if __name__ == "__main__":
    main()
