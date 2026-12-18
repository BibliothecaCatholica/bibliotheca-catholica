#!/usr/bin/env python3
"""Audio pilot (docs/SELF-HOSTING.md): synthesize a passage of a hosted text with an open-weight voice.

Usage: python3 tools/tts_pilot.py TEXT.txt OUT.wav --model VOICE.onnx [--start-line N] [--max-chars 1500]
Needs `pip install piper-tts` and a Piper voice (MIT-licensed engine; check the voice's own model card).
Not part of npm run build. The recording must be labelled as a synthetic voice wherever it is shown."""
import argparse, re, wave
from piper import PiperVoice, SynthesisConfig

ap = argparse.ArgumentParser()
ap.add_argument('text'); ap.add_argument('out')
ap.add_argument('--model', required=True)
ap.add_argument('--start-line', type=int, default=0)
ap.add_argument('--speaker', help='speaker name or number, for multi-speaker voices')
ap.add_argument('--max-chars', type=int, default=1500)
a = ap.parse_args()
lines = open(a.text, encoding='utf-8').read().split('\n')[a.start_line:]
paras, n = [], 0
for p in re.split(r'\n\s*\n', '\n'.join(lines)):
    p = re.sub(r'\s+', ' ', p).strip()
    if not p: continue
    paras.append(p); n += len(p)
    if n >= a.max_chars: break
voice = PiperVoice.load(a.model)
sid = None
if a.speaker is not None:
    m = voice.config.speaker_id_map
    sid = m[a.speaker] if a.speaker in m else int(a.speaker)
cfg = SynthesisConfig(speaker_id=sid)
with wave.open(a.out, 'wb') as w:
    first = True
    for p in paras:
        for chunk in voice.synthesize(p, syn_config=cfg):
            if first:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(chunk.sample_rate); first = False
            w.writeframes(chunk.audio_int16_bytes)
print('wrote', a.out, len(paras), 'paragraphs')
