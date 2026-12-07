"""3:07 part 3 (THE DOOR), sound. Acted lines come from the free Chatterbox Turbo model (made on GitHub), effects are synthesized here.
usage: python3 build_audio3.py ep3"""
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/onceyouwonder-factory/engine/src')
import tts_lib as T
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
import pyloudnorm as pyln
SR = 48000; FPS = 24; out = sys.argv[1]; NEXT = 'four'
S = json.load(open('/home/claude/onceyouwonder-factory/series/307/ep3/acting.json'))
TAKE = json.load(open(out + '/takes.json'))
GAP = dict(r1=0.4, n1=2.0, o1=3.6, n2=0.4, o2=0.4, n3=0.4, o3=0.5, n4=3.0, m1=3.3, n5=0.9, o4=0.4, m2=1.6, n6=2.6)
GAIN = dict(r1=0.8, n1=0.8, n4=0.7, n5=0.65, n6=0.75, o4=0.85)
def bp(x, lo, hi): return sosfilt(butter(4, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(4, f, 'lowpass', fs=SR, output='sos'), x)
def hp(x, f): return sosfilt(butter(2, f, 'highpass', fs=SR, output='sos'), x)
def trim(s):
    idx = np.where(np.abs(s) > 0.012)[0]; s = s[max(0, idx[0] - 900): idx[-1] + 2600]
    s[:300] *= np.linspace(0, 1, 300); s[-1200:] *= np.linspace(1, 0, 1200); return s / (np.max(np.abs(s)) + 1e-9) * 0.7
def phone(x):
    y = bp(x, 380, 3300); y = np.tanh(y * 3.2) * 0.42; return y + 0.004 * np.random.default_rng(1).standard_normal(y.size)
_ir = np.random.default_rng(3).standard_normal(int(SR * 0.5)) * np.exp(-np.arange(int(SR * 0.5)) / SR * 11); _ir = lp(_ir, 1800)
def door(x):       # a voice from the hallway, through a closed door: dull, with the echo of the corridor
    y = lp(hp(x, 110), 950) * 1.5; w = fftconvolve(y, _ir)[:y.size + int(SR * 0.4)]; y = np.pad(y, (0, int(SR * 0.4)))
    return (y + 0.05 * w / (np.abs(w).max() + 1e-9) * 6) * 0.62
t_cur = 0.0; lines = []; clips = []
for L in S['lines']:
    x, sr = sf.read(f"{out}/dl/{L['id']}_t{TAKE[L['id']]}.wav", dtype='float32'); s = trim(resample_poly(x, SR, sr)); n0 = s.size
    if L.get('fx') == 'phone': s = phone(s) * 0.9
    if L.get('fx') == 'door': s = door(s)
    s = s * GAIN.get(L['id'], 1.0); t_cur += GAP[L['id']]
    lines.append(dict(id=L['id'], who=L['who'], text=L['text'], t0=round(t_cur, 3), t1=round(t_cur + n0 / SR, 3))); clips.append((t_cur, s, L['who'])); t_cur += n0 / SR
k = T.load_kokoro('/home/claude/factory_models/kokoro/kokoro-v1.0.onnx', '/home/claude/factory_models/kokoro/voices-v1.0.bin')
END_TXT = 'Stay tuned for part %s. Follow once you wonder.' % NEXT
s, sr = k.create(END_TXT, voice='am_michael', speed=0.98, lang='en-us'); s = trim(resample_poly(np.asarray(s, np.float32), SR, sr))
t_cur += 5.2; lines.append(dict(id='end', who='END', text=END_TXT, t0=round(t_cur, 3), t1=round(t_cur + s.size / SR, 3))); clips.append((t_cur, s, 'END')); t_cur += s.size / SR
D = round(t_cur + 1.6, 2); N = int(D * SR); t = np.arange(N) / SR
voice = np.zeros(N); who_env = {}
for t0, s, who in clips:
    a = int(t0 * SR); s = s[:N - a]; voice[a:a + s.size] += s; who_env.setdefault(who, np.zeros(N))[a:a + s.size] += s
at = lambda i: next(l for l in lines if l['id'] == i)
ev = dict(lock=at('n1')['t0'] - 1.35, dial=at('o1')['t0'] - 3.1, pick=at('o1')['t0'] - 0.35, ding=at('n4')['t0'] - 2.4, steps=at('n4')['t1'] + 0.2, knock=at('m1')['t0'] - 1.5,
          keys=at('n6')['t0'] - 1.9, key=at('n6')['t1'] + 0.7, turn=at('n6')['t1'] + 1.9, end=at('end')['t0'] - 1.0)
def env(a, b, f=0.02): return np.clip((t - a) / f, 0, 1) * np.clip((b - t) / f, 0, 1)
def dec(t0, rate): return np.exp(-np.clip(t - t0, 0, None) * rate) * (t >= t0)
rng = np.random.default_rng(5); W = rng.standard_normal(N)
room = lp(W, 240) * 0.045 + 0.010 * np.sin(2 * np.pi * 50 * t)
def clack(t0, g=1.0): return (np.sin(2 * np.pi * 190 * (t - t0)) * dec(t0, 45) * 0.5 + bp(W, 900, 5200) * dec(t0, 70) * 0.45) * g
lock = clack(ev['lock'], 0.5) + bp(W, 2500, 7000) * sum(dec(ev['lock'] + 0.45 + i * 0.07, 60) for i in range(5)) * 0.12        # deadbolt, then the chain sliding in
DT = {'9': (852, 1477), '1': (697, 1209)}
dial = sum((np.sin(2 * np.pi * DT[c][0] * t) + np.sin(2 * np.pi * DT[c][1] * t)) * env(ev['dial'] + i * 0.28, ev['dial'] + i * 0.28 + 0.16, 0.01) for i, c in enumerate('911')) * 0.022
tone = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * env(ev['dial'] + 1.2, ev['dial'] + 2.3, 0.03) * 0.02
click = bp(W, 1500, 5000) * env(ev['pick'], ev['pick'] + 0.03, 0.004) * 0.2
ding = lp((np.sin(2 * np.pi * 1318 * t) + 0.5 * np.sin(2 * np.pi * 2637 * t)) * dec(ev['ding'], 3.2) + (np.sin(2 * np.pi * 1046 * t)) * dec(ev['ding'] + 0.45, 2.6), 1500) * 0.05   # elevator bell, far, behind the door
rumble = lp(W, 160) * env(ev['ding'] + 0.9, ev['ding'] + 2.3, 0.4) * 0.25                                                               # elevator doors sliding
steps = sum(lp(W, 260) * dec(ev['steps'] + i * 0.62, 26) * (0.5 + 0.12 * i) + np.sin(2 * np.pi * 62 * (t - ev['steps'] - i * 0.62)) * dec(ev['steps'] + i * 0.62, 30) * 0.2 for i in range(4)) * 0.55
knock = sum((np.sin(2 * np.pi * 150 * (t - ev['knock'] - i * 0.3)) * dec(ev['knock'] + i * 0.3, 38) * 0.8 + bp(W, 300, 1500) * dec(ev['knock'] + i * 0.3, 55) * 0.5) for i in range(3)) * 0.5
jr = np.random.default_rng(11); keys = np.zeros(N)
for i in range(16):
    t0 = ev['keys'] + jr.uniform(0, 1.3); f = jr.uniform(3200, 7200); keys += np.sin(2 * np.pi * f * (t - t0)) * dec(t0, jr.uniform(25, 60)) * jr.uniform(0.3, 1.0)
keys = lp(keys, 5200) * 0.022                                                                                                          # a ring of keys, behind the door
scrape = bp(W, 1800, 6000) * env(ev['key'], ev['key'] + 0.55, 0.05) * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * t)) * 0.05 + clack(ev['key'] + 0.6, 0.25)   # the key goes into the lock
turn = clack(ev['turn'], 1.0) + np.sin(2 * np.pi * 48 * t) * dec(ev['turn'], 1.5) * 0.4                                                  # the lock turns
n4 = at('n4'); tense = (np.sin(2 * np.pi * 61.7 * t) + 0.7 * np.sin(2 * np.pi * 65.4 * t) + 0.3 * np.sin(2 * np.pi * 185 * t)) * 0.055 * np.clip((t - ev['ding']) / 16, 0, 1) ** 1.2 * (t < ev['end'])
heart = sum(np.sin(2 * np.pi * 52 * t) * (dec(b, 22) + 0.7 * dec(b + 0.2, 22)) for b in np.arange(at('m2')['t1'], ev['turn'], 0.72)) * 0.22
E0 = ev['end']; ph = 2 * np.pi * np.cumsum(180 + 520 * np.clip((t - (E0 - 1.8)) / 1.8, 0, 1) ** 2) / SR
riser = (bp(W, 500, 4000) * 0.05 + np.sin(ph) * 0.02) * np.clip((t - (E0 - 1.8)) / 1.8, 0, 1) ** 2 * (t < E0)
dt_ = np.clip(t - E0, 0, None)
boom = (np.sin(2 * np.pi * (38 + 30 * np.exp(-dt_ * 9)) * dt_) * np.exp(-dt_ * 1.3) * 0.6 + lp(W, 700) * np.exp(-dt_ * 5) * 0.12) * (t >= E0)
outro = sum(np.sin(2 * np.pi * f * t) for f in (110.0, 164.8, 220.0, 329.6)) * 0.016 * np.clip((t - E0) / 0.8, 0, 1) * np.clip((D - t) / 1.2, 0, 1)
fx = room + lock + dial + tone + click + ding + rumble + steps + knock + keys + scrape + turn + tense + heart + riser + boom + outro
mixm = (voice + fx) * np.clip(t / 0.25, 0, 1) * np.clip((D - t) / 0.5, 0, 1)
meter = pyln.Meter(SR); mixm = mixm * 10 ** ((-15.0 - meter.integrated_loudness(mixm)) / 20); mixm = np.tanh(mixm * 1.05) / 1.05
sf.write(out + '/audio.wav', np.stack([mixm, np.roll(mixm, 70) * 0.97 + fx * 0.05], 1), SR, subtype='PCM_16')
nf = int(D * FPS) + 1; hop = SR // FPS
e = np.array([np.sqrt(np.mean(who_env['NORA'][i * hop:(i + 1) * hop] ** 2)) if (i + 1) * hop <= N else 0 for i in range(nf)])
e = np.clip(e / (np.percentile(e[e > 0.005], 92) + 1e-9), 0, 1) ** 0.7
for i in range(1, nf): e[i] = max(e[i], e[i - 1] * 0.55)
json.dump(dict(dur=D, fps=FPS, frames=int(round(D * FPS)), lines=lines, events={a: round(b, 3) for a, b in ev.items()}, mouth=[round(float(x), 3) for x in e]), open(out + '/timing.json', 'w'))
print('duration', D, 'loudness', round(meter.integrated_loudness(mixm), 1), 'peak', round(float(np.abs(mixm).max()), 2))
for l in lines: print(l['t0'], l['t1'], l['who'], '|', l['text'])
print(ev)
