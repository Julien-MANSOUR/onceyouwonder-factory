"""Speech recognition of a whole track against the script, tolerant of numbers written as digits. usage: words_check.py <audio> <script.json> <asr_dir>"""
import sys, json, re, subprocess, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_lib as V, asr_lib as A, soundfile as sf, difflib
audio, script_p, asr_dir = sys.argv[1:4]
if not audio.endswith('.wav'):
    import tempfile; tmp = os.path.join(tempfile.mkdtemp(), 'track.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', audio, '-vn', '-ac', '1', '-ar', '48000', '-c:a', 'pcm_s16le', tmp], check=True); audio = tmp
x = V.read_mono(audio); rec = A.load(asr_dir)
# recognise in overlapping windows of 30 s and stitch by time, long tracks are more reliable that way
words = []; win, hop = 30.0, 24.0; t0 = 0.0
while t0 < len(x) / V.SR:
    seg = x[int(t0 * V.SR):int((t0 + win) * V.SR)]
    if len(seg) < V.SR * 0.5: break
    _, ws = A.transcribe(rec, seg.astype(np.float32), V.SR)
    lo = t0 + (3.0 if t0 > 0 else -1); hi = t0 + hop + 3.0
    words += [(w, t0 + t) for w, t in ws if lo <= t0 + t < hi]; t0 += hop
NUM = {'36': 'thirty-six', '52': 'fifty-two', '11000': 'eleven thousand', '20': 'twenty', '5': 'five', '7': 'seven', '1': 'one'}
def norm(text):
    text = text.lower().replace('’', "'").replace('%', ' percent ')
    text = re.sub(r'(\d)[,](\d)', r'\1\2', text)
    text = re.sub(r'\b(\d+)\b', lambda m: NUM.get(m.group(1), m.group(1)), text)
    text = text.replace('-', ' ').replace('savannah', 'savanna')
    return re.sub(r"[^a-z0-9' ]", ' ', text).split()
script = norm(' '.join(p['text'] for p in json.load(open(script_p))['phrases'])); heard = norm(' '.join(w for w, _ in words))
sm = difflib.SequenceMatcher(None, script, heard, autojunk=False); ok = sum(b.size for b in sm.get_matching_blocks())
print('script words (after splitting hyphens):', len(script), 'matched:', ok)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag != 'equal': print('  %-8s script: %-34s heard: %s' % (tag, ' '.join(script[i1:i2]), ' '.join(heard[j1:j2])))
