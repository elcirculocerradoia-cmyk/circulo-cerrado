"""
Lee guion.json y deja assets/voz-original.wav con la voz de voz-referencia.wav (Chatterbox, libre, en CPU).
Se lanza con el Python que tiene chatterbox-tts (variable CLON_PYTHON), desde la carpeta del short.
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np
from chatterbox.tts import ChatterboxTTS

beats = json.loads(Path("guion.json").read_text(encoding="utf-8"))["beats"]
modelo = ChatterboxTTS.from_pretrained(device="cpu")
modelo.prepare_conditionals(str(Path(__file__).with_name("voz-referencia.wav")), exaggeration=0.7)
partes = []
for i, b in enumerate(beats, 1):
    audio = modelo.generate(b["texto"].strip(), exaggeration=0.7, cfg_weight=0.3).squeeze().numpy()
    partes += [audio, np.zeros(int(modelo.sr * 0.12))]
    print(f"  frase {i}/{len(beats)}", flush=True)
x = np.clip(np.concatenate(partes), -1, 1)
Path("assets").mkdir(exist_ok=True)
with wave.open("assets/voz-original.wav", "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(modelo.sr)
    w.writeframes((x * 32767).astype(np.int16).tobytes())
