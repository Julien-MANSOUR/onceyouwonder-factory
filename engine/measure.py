"""Speaks the script once to measure it, then prints the second where the voice should end and the film length.
usage: measure.py <kokoro.onnx> <voices.bin> <script.json>"""
import sys, json, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))
import numpy as np, voice_lib as V, tts_lib as T
model, voices, script_p = sys.argv[1:4]
sc = json.load(open(script_p)); P = sc['phrases']; k = T.load_kokoro(model, voices)
speech = sum(len(T.synth(k, p.get('say', p['text']), sc['voice'], 1.03, 'en-us')) for p in P) / V.SR
gaps = sum(p['gap'] for p in P[:-1])
end = 0.32 + speech + gaps; film = round((end + 1.9) * 2) / 2
print(f'{end:.2f} {film:.1f}')
