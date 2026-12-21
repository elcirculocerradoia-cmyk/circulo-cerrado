"""Pop captions: 1-2 lowercase words, white Poppins ExtraBold with a black outline and a soft shadow, centred at
68 % of the height, inside a 12 % side margin, popping in (50 % -> 112 % -> 100 % in 0.17 s) on every new chunk."""
import os

import skia

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'Poppins-ExtraBold.ttf')
Y = 0.68
SIZE = 104          # px at 1080 wide
MAX_W = 0.76        # of the frame width


def width_of(text, size=SIZE):
    return skia.Font(skia.Typeface.MakeFromFile(FONT), size).measureText(text)


def chunk_at(caps, t):
    cur = None
    for c in caps:
        if t >= c['s']:
            cur = c
        else:
            break
    if cur and t < cur.get('e', 1e9):
        return cur
    return None


class Captions:
    def __init__(self, w, plan):
        self.k = w / 1080.0
        self.plan = plan
        tf = skia.Typeface.MakeFromFile(FONT)
        self.font = skia.Font(tf, SIZE)
        self.fill = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
        self.stroke = skia.Paint(AntiAlias=True, Color=skia.ColorSetRGB(18, 16, 24), Style=skia.Paint.kStroke_Style,
                                 StrokeWidth=20, StrokeJoin=skia.Paint.kRound_Join)
        self.yellow = skia.Paint(AntiAlias=True, Color=skia.ColorSetRGB(255, 224, 48))
        self.shadow = skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(90, 0, 0, 0),
                                 MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9))

    def text_of(self, cap):
        return ' '.join(cap['words']).upper()

    def _tinted(self, c, txt, w, y, k, scale, alpha_fill):
        blob = skia.TextBlob.MakeFromString(txt, self.font)
        c.drawTextBlob(blob, -w / 2 + 4, y + 4, self.shadow)
        c.drawTextBlob(blob, -w / 2, y, self.stroke)
        return blob

    def draw(self, c, t):
        self._hook(c, t)
        cap = chunk_at(self.plan.get('captions', []), t)
        if not cap:
            return
        words = [x.upper() for x in cap['words']]
        txt = ' '.join(words)
        age = t - cap['s']
        s = 0.5 + 0.62 * min(1, age / 0.09) if age < 0.09 else 1.12 - 0.12 * min(1, (age - 0.09) / 0.08)
        w = self.font.measureText(txt)
        fit = min(1.0, 1080 * MAX_W / max(1, w))
        idx = int(cap['s'] * 10)
        c.save()
        c.scale(self.k, self.k)
        c.translate(540, 1920 * Y)
        c.scale(s * fit, s * fit)
        blob = skia.TextBlob.MakeFromString(txt, self.font)
        c.drawTextBlob(blob, -w / 2 + 4, 40, self.shadow)
        c.drawTextBlob(blob, -w / 2, 36, self.stroke)
        # blanco y amarillo: la última palabra del trozo (o alternando si es una sola) en amarillo
        x = -w / 2
        for j, wd in enumerate(words):
            piece = wd + (' ' if j < len(words) - 1 else '')
            amarillo = (j == len(words) - 1) if len(words) > 1 else (idx % 2 == 1)
            p = self.yellow if amarillo else self.fill
            c.drawTextBlob(skia.TextBlob.MakeFromString(piece, self.font), x, 36, p)
            x += self.font.measureText(piece)
        c.restore()

    def _hook(self, c, t):
        """Gancho: el peor momento, en letras enormes durante los primeros ~2,3 s."""
        h = self.plan.get('hook')
        if not h or t > 2.3:
            return
        txt = h.replace('*', '').upper()
        big = skia.Font(skia.Typeface.MakeFromFile(FONT), 150)
        w = big.measureText(txt)
        fit = min(1.0, 1080 * 0.88 / max(1, w))
        age = max(0.0, t)
        pop = 1.0 + max(0.0, 0.18 - age) * 2.2
        c.save()
        c.scale(self.k, self.k)
        c.translate(540, 1920 * 0.16)
        c.rotate(-2.0)
        c.scale(pop * fit, pop * fit)
        blob = skia.TextBlob.MakeFromString(txt, big)
        st = skia.Paint(AntiAlias=True, Color=skia.ColorSetRGB(18, 16, 24), Style=skia.Paint.kStroke_Style, StrokeWidth=26,
                        StrokeJoin=skia.Paint.kRound_Join)
        c.drawTextBlob(blob, -w / 2 + 6, 56, self.shadow)
        c.drawTextBlob(blob, -w / 2, 52, st)
        c.drawTextBlob(blob, -w / 2, 52, self.yellow)
        c.restore()
