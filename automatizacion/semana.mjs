#!/usr/bin/env node
// Saca los datos de la semana del canal para la reseña de los domingos.
// Copiado de Curiosidades Animadas (28/11) y adaptado a Círculo Cerrado: vídeos largos,
// sin Shorts; el tema, el mundo y el diseño de portada salen del historial (cifrado en el
// repo: el workflow lo abre antes con privado.sh).
//
//   node semana.mjs [--dias 7] [--salida semana.json]
//
// Necesita YT_CLIENT_ID, YT_CLIENT_SECRET y YT_REFRESH_TOKEN con los permisos de
// lectura (youtube.readonly + yt-analytics.readonly; mira autorizar.mjs).
//
// Todo lo que sale aquí son NÚMEROS medidos: nada de opiniones. La reseña la escribe
// después Claude, solo a partir de este archivo.
//
// OJO: YouTube Analytics va con 2-3 días de retraso. Para los vídeos de los últimos días
// se añaden los contadores públicos (casi en tiempo real) y se marca "datos_parciales".

import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const AQUI = dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2);
const flag = (n, d) => { const i = argv.indexOf(`--${n}`); return i >= 0 ? argv[i + 1] : d; };
const DIAS = Number(flag("dias", "7"));
const SALIDA = flag("salida", "semana.json");
const CANAL = flag("canal", "circulo-cerrado");

const { YT_CLIENT_ID: ID, YT_CLIENT_SECRET: SECRETO, YT_REFRESH_TOKEN: REFRESCO } = process.env;
if (!ID || !SECRETO || !REFRESCO) { console.error("Faltan YT_CLIENT_ID, YT_CLIENT_SECRET o YT_REFRESH_TOKEN."); process.exit(1); }

// Reintenta: el 29/11 la primera conexión a Google desde GitHub se cortó (ETIMEDOUT).
const fetchR = async (url, op = {}) => {
  for (let i = 1; ; i++) {
    try { return await fetch(url, op); }
    catch (e) { if (i >= 4) throw e; await new Promise((r) => setTimeout(r, 5000 * i)); }
  }
};
const tk = await (await fetchR("https://oauth2.googleapis.com/token", {
  method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
  body: new URLSearchParams({ client_id: ID, client_secret: SECRETO, refresh_token: REFRESCO, grant_type: "refresh_token" }),
})).json();
if (!tk.access_token) { console.error("No he podido entrar:", tk.error); process.exit(1); }
const H = { Authorization: `Bearer ${tk.access_token}` };
const api = async (url) => {
  const r = await fetchR(url, { headers: H });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(`${r.status} ${d.error?.message || ""} — ${url.split("?")[0]}`);
  return d;
};

const dia = (d) => d.toISOString().slice(0, 10);
const hoy = new Date();
const desde = new Date(hoy.getTime() - DIAS * 86400000);
const antes = new Date(desde.getTime() - DIAS * 86400000);

// ── Los vídeos: los de la semana y los de la semana anterior (para comparar) ──
const ledger = (() => { try { return JSON.parse(readFileSync(join(AQUI, "canales", `${CANAL}-programados.json`), "utf8")); } catch { return []; } })();
const historial = (() => { try { return readFileSync(join(AQUI, "canales", `${CANAL}-historial.md`), "utf8"); } catch { return ""; } })();
// Línea del historial: «- 2026-11-28 · mundo · título — tema · portada: retrato»
const delHistorial = (titulo) => {
  const l = historial.split("\n").find((x) => x.includes(titulo)) || "";
  const [antes, despues = ""] = l.split(" — ");
  const mundo = (antes.split(" · ")[1] || "").trim() || null;
  const [tema, portada] = despues.split(" · portada: ");
  return { mundo, tema: (tema || "").trim() || null, portada: (portada || "").trim() || null };
};

// También los que están en el canal aunque no estén en el ledger (subidos a mano, etc.)
const canal = (await api("https://www.googleapis.com/youtube/v3/channels?part=id,statistics,contentDetails&mine=true")).items?.[0];
if (!canal) throw new Error("No encuentro el canal.");
const subidas = canal.contentDetails.relatedPlaylists.uploads;
const lista = await api(`https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=50&playlistId=${subidas}`);
const ids = [...new Set([...lista.items.map((i) => i.contentDetails.videoId), ...ledger.map((x) => x.videoId)])];

const info = [];
for (let i = 0; i < ids.length; i += 50) {
  const d = await api(`https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,contentDetails,status&id=${ids.slice(i, i + 50).join(",")}`);
  info.push(...d.items);
}
const seg = (iso) => { const m = iso.match(/PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/) || []; return (+m[1] || 0) * 3600 + (+m[2] || 0) * 60 + (+m[3] || 0); };
const publicado = (v) => new Date(v.status.publishAt || v.snippet.publishedAt);
const videos = info
  .filter((v) => v.status.privacyStatus === "public" && publicado(v) >= antes && publicado(v) <= hoy)
  .map((v) => {
    const h = delHistorial(v.snippet.title);
    return {
      id: v.id, titulo: v.snippet.title, publicado: publicado(v).toISOString(),
      dia_semana: publicado(v).toLocaleDateString("es-ES", { weekday: "long", timeZone: "Europe/Madrid" }),
      hora_madrid: publicado(v).toLocaleTimeString("es-ES", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Madrid" }),
      semana: publicado(v) >= desde ? "esta" : "anterior",
      duracion_s: seg(v.contentDetails.duration),
      mundo: h.mundo, tema: h.tema, diseno_portada: h.portada,
      publico: { vistas: +v.statistics.viewCount || 0, me_gusta: +v.statistics.likeCount || 0, comentarios: +v.statistics.commentCount || 0 },
    };
  })
  .sort((a, b) => a.publicado.localeCompare(b.publicado));

// ── YouTube Analytics por vídeo ──
const MET = ["views", "engagedViews", "estimatedMinutesWatched", "averageViewDuration", "averageViewPercentage",
  "likes", "comments", "shares", "subscribersGained", "subscribersLost"];
const rep = async (metrics, extra) => api(`https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&startDate=${dia(antes)}&endDate=${dia(hoy)}&metrics=${metrics.join(",")}${extra}`);
let metricas = MET;
let porVideo = { columnHeaders: [{ name: "video" }], rows: [] };
if (videos.length) try { porVideo = await rep(metricas, `&dimensions=video&filters=video==${videos.map((v) => v.id).join(",")}`); }
catch (e) { metricas = MET.filter((m) => m !== "engagedViews"); if (videos.length) porVideo = await rep(metricas, `&dimensions=video&filters=video==${videos.map((v) => v.id).join(",")}`); }
const cab = porVideo.columnHeaders.map((c) => c.name);
for (const fila of porVideo.rows || []) {
  const v = videos.find((x) => x.id === fila[0]);
  if (v) v.analytics = Object.fromEntries(cab.slice(1).map((n, i) => [n, fila[i + 1]]));
}

// ── Retención: cuánta gente sigue en cada momento ──
for (const v of videos) {
  try {
    const r = await api(`https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&startDate=${dia(antes)}&endDate=${dia(hoy)}&metrics=audienceWatchRatio,relativeRetentionPerformance&dimensions=elapsedVideoTimeRatio&filters=video==${v.id}`);
    const filas = r.rows || [];
    if (!filas.length) continue;
    const en = (x) => { const f = filas.reduce((a, b) => (Math.abs(b[0] - x) < Math.abs(a[0] - x) ? b : a)); return Math.round(f[1] * 100); };
    let caida = { en_s: null, puntos: 0 };
    for (let i = 1; i < filas.length; i++) {
      const p = (filas[i - 1][1] - filas[i][1]) * 100;
      if (p > caida.puntos) caida = { en_s: Math.round(filas[i][0] * v.duracion_s * 10) / 10, puntos: Math.round(p * 10) / 10 };
    }
    v.retencion = {
      a_los_3s_pct: en(3 / Math.max(v.duracion_s, 1)), a_los_30s_pct: en(30 / Math.max(v.duracion_s, 1)),
      al_minuto_pct: en(60 / Math.max(v.duracion_s, 1)), al_25_pct: en(0.25), a_la_mitad_pct: en(0.5),
      al_75_pct: en(0.75), al_final_pct: en(0.97),
      mayor_caida: caida,
      frente_a_videos_parecidos: Math.round(filas.reduce((a, f) => a + (f[2] || 0), 0) / filas.length * 100) / 100,
      nota: "porcentaje de los que empezaron el vídeo que siguen viéndolo en ese punto",
    };
  } catch { /* sin retención todavía (pasa en vídeos de 1-2 días) */ }
  const horas = (hoy - new Date(v.publicado)) / 3600000;
  v.datos_parciales = horas < 72;
}

// ── El canal entero: esta semana frente a la anterior ──
const totales = async (a, b) => {
  const url = (m) => `https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&startDate=${dia(a)}&endDate=${dia(b)}&metrics=${m.join(",")}`;
  let r;
  try { r = await api(url(metricas)); }
  catch { metricas = metricas.filter((m) => m !== "engagedViews"); r = await api(url(metricas)); }
  const c = r.columnHeaders.map((x) => x.name);
  return Object.fromEntries(c.map((n, i) => [n, (r.rows?.[0] || [])[i] ?? 0]));
};
// ── De dónde viene la gente (esta semana) ──
const reparto = async (dim, extra = "") => {
  try {
    const r = await api(`https://youtubeanalytics.googleapis.com/v2/reports?ids=channel==MINE&startDate=${dia(desde)}&endDate=${dia(hoy)}&metrics=views,estimatedMinutesWatched&dimensions=${dim}&sort=-views${extra}`);
    return (r.rows || []).map((f) => ({ [dim]: f[0], vistas: f[1], minutos: f[2] }));
  } catch (e) { return { error: String(e.message).slice(0, 120) }; }
};
const salida = {
  generado: hoy.toISOString(),
  periodo: { esta_semana: [dia(desde), dia(hoy)], semana_anterior: [dia(antes), dia(desde)] },
  aviso: "YouTube Analytics va con 2-3 días de retraso: los vídeos con datos_parciales=true tienen números incompletos (mira 'publico', que sí está al día).",
  canal: {
    suscriptores_ahora: +canal.statistics.subscriberCount || 0, vistas_totales: +canal.statistics.viewCount || 0,
    esta_semana: await totales(desde, hoy), semana_anterior: await totales(antes, desde),
  },
  fuentes_de_trafico: await reparto("insightTrafficSourceType"),
  aparatos: await reparto("deviceType"),
  paises: await reparto("country", "&maxResults=5"),
  no_lo_da_la_api: ["vistos frente a omitidos (solo en YouTube Studio)",
    "impresiones y CTR de la miniatura (solo en YouTube Studio)"],
  videos,
};
writeFileSync(SALIDA, JSON.stringify(salida, null, 2) + "\n");
console.log(`✓ ${videos.length} vídeos (${videos.filter((v) => v.semana === "esta").length} de esta semana) → ${SALIDA}`);
