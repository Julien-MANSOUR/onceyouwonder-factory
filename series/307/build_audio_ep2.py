"""3:07 part 2, sound draft. Acted lines come from the free Chatterbox Turbo model (made on GitHub), effects are synthesized here.
usage: python3 build_audio2.py ep2"""
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/onceyouwonder-factory/engine/src')
import tts_lib as T
from scipy.signal import butter, sosfilt, resample_poly
import pyloudnorm as pyln
SR = 48000; FPS = 24; out = sys.argv[1]
S = json.load(open('/home/claude/onceyouwonder-factory/series/307/ep2/acting.json'))
TAKE = json.load(open(out + '/takes.json'))
GAP = dict(r1=0.4, n1=1.3, n2=1.0, n3=0.7, d1=2.5, n4=0.35, d2=0.35, n5=0.3, d3=0.45, n6=0.4, d4=0.4, n7=1.0, n8=1.9, d5=0.3, n9=1.9)
GAIN = dict(r1=0.8, n4=0.85, n7=0.85, n8=0.7, n9=0.8)
def bp(x, lo, hi): return sosfilt(butter(4, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(4, f, 'lowpass', fs=SR, output='sos'), x)
def trim(s):
    idx = np.where(np.abs(s) > 0.012)[0]; s = s[max(0, idx[0] - 900): idx[-1] + 2600]
    s[:300] *= np.linspace(0, 1, 300); s[-1200:] *= np.linspace(1, 0, 1200); return s / (np.max(np.abs(s)) + 1e-9) * 0.7
def phone(x):
    y = bp(x, 380, 3300); y = np.tanh(y * 3.2) * 0.42; return y + 0.004 * np.random.default_rng(1).standard_normal(y.size)
def intercom(x):
    y = bp(x, 500, 2600); y = np.tanh(y * 5.0) * 0.36; return y + 0.012 * bp(np.random.default_rng(2).standard_normal(y.size), 300, 3000)
t_cur = 0.0; lines = []; clips = []
for L in S['lines']:
    x, sr = sf.read(f"{out}/dl/{L['id']}_t{TAKE[L['id']]}.wav", dtype='float32'); s = trim(resample_poly(x, SR, sr))
    if L.get('fx') == 'phone': s = phone(s) * 0.9
    if L.get('fx') == 'intercom': s = intercom(s)
    s = s * GAIN.get(L['id'], 1.0); t_cur += GAP[L['id']]
    lines.append(dict(id=L['id'], who=L['who'], text=L['text'], t0=round(t_cur, 3), t1=round(t_cur + s.size / SR, 3))); clips.append((t_cur, s, L['who'])); t_cur += s.size / SR
k = T.load_kokoro('/home/claude/factory_models/kokoro/kokoro-v1.0.onnx', '/home/claude/factory_models/kokoro/voices-v1.0.bin')
s, sr = k.create('Stay tuned for part three. Follow once you wonder.', voice='am_michael', speed=0.98, lang='en-us'); s = trim(resample_poly(np.asarray(s, np.float32), SR, sr))
t_cur += 2.6; lines.append(dict(id='end', who='END', text='Stay tuned for part three. Follow once you wonder.', t0=round(t_cur, 3), t1=round(t_cur + s.size / SR, 3))); clips.append((t_cur, s, 'END')); t_cur += s.size / SR
D = round(t_cur + 1.6, 2); N = int(D * SR); t = np.arange(N) / SR
voice = np.zeros(N); who_env = {}
for t0, s, who in clips:
    a = int(t0 * SR); voice[a:a + s.size] += s[:N - a]; who_env.setdefault(who, np.zeros(N))[a:a + s.size] += s[:N - a]
at = lambda i: next(l for l in lines if l['id'] == i)
ev = dict(horn=at('n1')['t0'] - 0.95, ring=at('d1')['t0'] - 2.05, pick=at('d1')['t0'] - 0.35, slam=at('n8')['t0'] - 1.35, text=at('n9')['t0'] - 1.3, end=at('end')['t0'] - 1.0)
def env(a, b, f=0.02): return np.clip((t - a) / f, 0, 1) * np.clip((b - t) / f, 0, 1)
rng = np.random.default_rng(5)
room = lp(rng.standard_normal(N), 240) * 0.045 + 0.010 * np.sin(2 * np.pi * 50 * t)
car = lp(rng.standard_normal(N), 110) * (1 + 0.5 * np.sin(2 * np.pi * 23 * t)) * 0.10 * np.clip((ev['end'] - t) / 0.5, 0, 1)        # engine outside, heard through the window
tone = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * env(ev['ring'], ev['ring'] + 1.1, 0.03) * 0.02    # she is calling him: ring tone in her ear
saw = lambda f: 2 * ((f * t) % 1) - 1
horn = lp((saw(415) + saw(523)) * env(ev['horn'], ev['horn'] + 0.35, 0.03), 1100) * 0.035                                    # short horn from the street
ds = np.clip(t - ev['slam'], 0, None); slam = (np.sin(2 * np.pi * 70 * ds) * np.exp(-ds * 16) * 0.5 + lp(rng.standard_normal(N), 1200) * np.exp(-ds * 30) * 0.25) * (t >= ev['slam']) * 0.6   # car door
click = bp(rng.standard_normal(N), 1500, 5000) * env(ev['pick'], ev['pick'] + 0.03, 0.004) * 0.2
def buzz(t0):
    y = sum(np.sign(np.sin(2 * np.pi * 155 * t)) * env(t0 + i * 0.55, t0 + i * 0.55 + 0.36) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t)) for i in range(2)); return lp(y, 900) * 0.10
d3 = at('d3'); tense = (np.sin(2 * np.pi * 61.7 * t) + 0.7 * np.sin(2 * np.pi * 65.4 * t) + 0.3 * np.sin(2 * np.pi * 185 * t)) * 0.05 * np.clip((t - d3['t0']) / 14, 0, 1) ** 1.3 * (t < ev['end'])
hit = np.sin(2 * np.pi * 43 * t) * np.exp(-np.clip(t - ev['slam'], 0, None) * 1.4) * (t >= ev['slam']) * 0.35
E0 = ev['end']; ph = 2 * np.pi * np.cumsum(180 + 520 * np.clip((t - (E0 - 1.8)) / 1.8, 0, 1) ** 2) / SR
riser = (bp(rng.standard_normal(N), 500, 4000) * 0.05 + np.sin(ph) * 0.02) * np.clip((t - (E0 - 1.8)) / 1.8, 0, 1) ** 2 * (t < E0)
dt_ = np.clip(t - E0, 0, None)
boom = (np.sin(2 * np.pi * (38 + 30 * np.exp(-dt_ * 9)) * dt_) * np.exp(-dt_ * 1.3) * 0.6 + lp(rng.standard_normal(N), 700) * np.exp(-dt_ * 5) * 0.12) * (t >= E0)
outro = sum(np.sin(2 * np.pi * f * t) for f in (110.0, 164.8, 220.0, 329.6)) * 0.016 * np.clip((t - E0) / 0.8, 0, 1) * np.clip((D - t) / 1.2, 0, 1)
fx = room + car + tone + horn + slam + click + buzz(ev['text']) + tense + hit + riser + boom + outro
mixm = (voice + fx) * np.clip(t / 0.25, 0, 1) * np.clip((D - t) / 0.5, 0, 1)
meter = pyln.Meter(SR); mixm = mixm * 10 ** ((-15.0 - meter.integrated_loudness(mixm)) / 20); mixm = np.tanh(mixm * 1.05) / 1.05
sf.write(out + '/audio.wav', np.stack([mixm, np.roll(mixm, 70) * 0.97 + fx * 0.05], 1), SR, subtype='PCM_16')
nf = int(D * FPS) + 1; hop = SR // FPS; mouths = {}
for who in ('NORA',):
    e = np.array([np.sqrt(np.mean(who_env[who][i * hop:(i + 1) * hop] ** 2)) if (i + 1) * hop <= N else 0 for i in range(nf)])
    e = np.clip(e / (np.percentile(e[e > 0.005], 92) + 1e-9), 0, 1) ** 0.7
    for i in range(1, nf): e[i] = max(e[i], e[i - 1] * 0.55)
    mouths[who] = [round(float(x), 3) for x in e]
json.dump(dict(dur=D, fps=FPS, frames=int(round(D * FPS)), lines=lines, events={a: round(b, 3) for a, b in ev.items()}, mouth=mouths['NORA']), open(out + '/timing.json', 'w'))
print('duration', D, 'loudness', round(meter.integrated_loudness(mixm), 1), 'peak', round(float(np.abs(mixm).max()), 2))
for l in lines: print(l['t0'], l['t1'], l['who'], '|', l['text'])
print(ev)
