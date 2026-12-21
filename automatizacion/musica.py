"""
Música de fondo propia, hecha con código: ritmo animado a 110 BPM en do mayor (bombo, caja, platillo, bajo y melodía).
    python musica.py CARPETA   ->  CARPETA/music.wav   (el motor la baja bajo la voz él solo)
"""
import sys
import wave
from pathlib import Path

import numpy as np

SR = 48000
PASO = 60 / 110 / 4                      # semicorchea
ACORDES = [(48, [72, 76, 79]), (45, [69, 72, 76]), (41, [69, 72, 77]), (43, [71, 74, 79])]   # C Am F G
MELODIA = [0, None, None, 1, None, None, 2, None, 1, None, None, None, 2, None, 1, None]


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def t_(dur):
    return np.arange(int(dur * SR)) / SR


def bombo():
    t = t_(0.22)
    return np.sin(2 * np.pi * (48 * t + 90 * 0.03 * (1 - np.exp(-t / 0.03)))) * np.exp(-t / 0.08)


def caja(rng):
    t = t_(0.18)
    return (rng.uniform(-1, 1, len(t)) * 0.7 + np.sin(2 * np.pi * 190 * t) * 0.4) * np.exp(-t / 0.05)


def plato(rng):
    t = t_(0.05)
    return np.diff(rng.uniform(-1, 1, len(t) + 1)) * np.exp(-t / 0.012)


def nota(n, dur, caida, brillo):
    t = t_(dur)
    s = np.sin(2 * np.pi * hz(n) * t) + brillo * np.sin(2 * np.pi * 2 * hz(n) * t)
    return s * np.exp(-t / caida) * np.minimum(1, t / 0.005)


def pista():
    """Cuatro compases que se repiten sin costura (el motor la pone en bucle)."""
    rng = np.random.default_rng(7)
    total = int(64 * PASO * SR)
    x = np.zeros(total)

    def pon(paso, sonido, vol):
        i = int(paso * PASO * SR)
        idx = (np.arange(len(sonido)) + i) % total
        x[idx] += sonido * vol

    for c, (bajo, acorde) in enumerate(ACORDES):
        base = c * 16
        for p in (0, 7, 10):
            pon(base + p, bombo(), 0.9)
        for p in (4, 12):
            pon(base + p, caja(rng), 0.45)
        for p in range(0, 16, 2):
            pon(base + p, plato(rng), 0.18 if p % 4 else 0.28)
        for p, sube in ((0, 0), (3, 0), (7, 12), (10, 0), (14, 7)):
            pon(base + p, nota(bajo - 12 + sube, 0.3, 0.14, 0.3), 0.55)
        for p, g in enumerate(MELODIA):
            if g is not None:
                pon(base + p, nota(acorde[g], 0.4, 0.11, 0.25), 0.22)
    return x / np.max(np.abs(x)) * 0.8


if __name__ == "__main__":
    x = pista()
    with wave.open(str(Path(sys.argv[1]) / "music.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
