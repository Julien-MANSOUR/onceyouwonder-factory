"""3:07, voices and sound for one part. Free voice model (Kokoro), every effect is synthesized here.
usage: python3 build_audio.py ep1/script.json ep1"""
import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/onceyouwonder-factory/engine/src')
import tts_lib as T
from scipy.signal import butter, sosfilt, resample_poly
import pyloudnorm as pyln
SR = 48000; FPS = 24
script = json.load(open(sys.argv[1])); out = sys.argv[2]
k = T.load_kokoro('/home/claude/factory_models/kokoro/kokoro-v1.0.onnx', '/home/claude/factory_models/kokoro/voices-v1.0.bin')
def say(text, voice, speed):
    s, sr = k.create(text, voice=voice, speed=speed, lang='en-us'); s = np.asarray(s, np.float32)
    s = resample_poly(s, SR, sr) if sr != SR else s
    idx = np.where(np.abs(s) > 0.01)[0]; s = s[max(0, idx[0] - 600): idx[-1] + 2400]
    return s / (np.max(np.abs(s)) + 1e-9) * 0.7
def bp(x, lo, hi): return sosfilt(butter(4, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(4, f, 'lowpass', fs=SR, output='sos'), x)
def phone(x):   # her own voice, heard through a small phone speaker
    y = bp(x, 380, 3300); y = np.tanh(y * 3.2) * 0.42
    y += 0.004 * np.random.default_rng(1).standard_normal(y.size)
    return y
t_cur = script['start']; lines = []; clips = []
for L in script['lines']:
    t_cur += L.get('gap', 0.3)
    s = say(L['text_say'] if 'text_say' in L else L['text'], L['voice'], L.get('speed', 1.0))
    if L['who'] == 'VOICE': s = phone(s)
    if L.get('gain'): s = s * L['gain']
    lines.append(dict(id=L['id'], who=L['who'], text=L['text'], t0=round(t_cur, 3), t1=round(t_cur + s.size / SR, 3))); clips.append((t_cur, s, L['who']))
    t_cur += s.size / SR
D = round(t_cur + 1.6, 2); N = int(D * SR); t = np.arange(N) / SR
voice = np.zeros(N); live = np.zeros(N)
for t0, s, who in clips:
    a = int(t0 * SR); voice[a:a + s.size] += s[:N - a]
    if who == 'NORA': live[a:a + s.size] += s[:N - a]
ev = {}
def at(i): return next(l for l in lines if l['id'] == i)
ev['buzz1'] = script['buzz1']; ev['play'] = at(script.get('play_at', 'v1'))['t0'] - 0.5; ev['buzz2'] = at('v2')['t1'] + 0.75; ev['lights'] = ev['buzz2'] + 0.55; ev['horn'] = ev['lights'] + 0.75; ev['end'] = at('end')['t0'] - script.get('end_lead', 0.25)
def env(a, b, f=0.02): return np.clip((t - a) / f, 0, 1) * np.clip((b - t) / f, 0, 1)
def buzz(t0):
    y = np.zeros(N)
    for i in range(2):
        a = t0 + i * 0.55; y += np.sign(np.sin(2 * np.pi * 155 * t)) * env(a, a + 0.36) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t))
    return lp(y, 900) * 0.11
rng = np.random.default_rng(5)
room = lp(rng.standard_normal(N), 240) * 0.05 + 0.012 * np.sin(2 * np.pi * 50 * t)
pad = sum(np.sin(2 * np.pi * f * t + i * 1.3) * (0.6 + 0.4 * np.sin(2 * np.pi * (0.07 + 0.02 * i) * t)) for i, f in enumerate((110.0, 164.8, 220.0, 261.6))) * 0.012 * np.clip(t / 3, 0, 1)
v2 = at('v2'); tense = (np.sin(2 * np.pi * 61.7 * t) + 0.7 * np.sin(2 * np.pi * 65.4 * t) + 0.3 * np.sin(2 * np.pi * 185 * t)) * 0.05 * np.clip((t - v2['t0']) / (v2['t1'] - v2['t0'] + 3), 0, 1) ** 1.3
hit = np.sin(2 * np.pi * 43 * t) * np.exp(-np.clip(t - v2['t1'] - 0.1, 0, None) * 1.6) * (t >= v2['t1'] + 0.1) * 0.5
click = bp(rng.standard_normal(N), 1500, 5000) * env(ev['play'], ev['play'] + 0.03, 0.004) * 0.25
saw = lambda f: 2 * ((f * t) % 1) - 1
horn = lp((saw(415) + saw(523)) * env(ev['horn'], ev['horn'] + 0.42, 0.03) + (saw(415) + saw(523)) * env(ev['horn'] + 0.6, ev['horn'] + 0.82, 0.03), 1400) * 0.055
engine = lp(rng.standard_normal(N), 110) * (1 + 0.5 * np.sin(2 * np.pi * 23 * t)) * 0.33 * np.clip((t - ev['lights']) / 1.2, 0, 1) * np.clip((ev['end'] - t) / 0.5, 0, 1)
# smooth ending: a rising sound, a deep soft boom, then a calm held chord under the last words
E0 = ev['end']
ph = 2 * np.pi * np.cumsum(180 + 520 * np.clip((t - (E0 - 1.8)) / 1.8, 0, 1) ** 2) / SR
riser = (bp(rng.standard_normal(N), 500, 4000) * 0.05 + np.sin(ph) * 0.02) * np.clip((t - (E0 - 1.8)) / 1.8, 0, 1) ** 2 * (t < E0)
dt_ = np.clip(t - E0, 0, None)
boom = (np.sin(2 * np.pi * (38 + 30 * np.exp(-dt_ * 9)) * dt_) * np.exp(-dt_ * 1.3) * 0.6 + lp(rng.standard_normal(N), 700) * np.exp(-dt_ * 5) * 0.12) * (t >= E0)
outro = sum(np.sin(2 * np.pi * f * t) for f in (110.0, 164.8, 220.0, 329.6)) * 0.016 * np.clip((t - E0) / 0.8, 0, 1) * np.clip((D - t) / 1.2, 0, 1)
ring = sum(buzz(ev['buzz1'] + 1.8 * i) * (1.0 if i == 0 else 0.55) for i in range(8) if ev['buzz1'] + 1.8 * i + 0.9 < ev['play']) if script.get('ringing') else buzz(ev['buzz1'])
fx = riser + boom + outro + room + pad + tense + hit + click + ring + buzz(ev['buzz2']) + horn + engine
mixm = voice * 1.0 + fx
mixm *= np.clip(t / 0.25, 0, 1) * np.clip((D - t) / 0.5, 0, 1)
meter = pyln.Meter(SR); mixm = mixm * 10 ** ((-15.0 - meter.integrated_loudness(mixm)) / 20); mixm = np.tanh(mixm * 1.05) / 1.05
st = np.stack([mixm, np.roll(mixm, 70) * 0.97 + fx * 0.05], 1)
sf.write(out + '/audio.wav', st, SR, subtype='PCM_16')
# mouth opening per film frame, from Nora's own spoken lines only
nf = int(D * FPS) + 1; hop = SR // FPS
e = np.array([np.sqrt(np.mean(live[i * hop:(i + 1) * hop] ** 2)) if (i + 1) * hop <= N else 0 for i in range(nf)])
e = e / (np.percentile(e[e > 0.005], 92) + 1e-9) if (e > 0.005).any() else e
e = np.clip(e, 0, 1) ** 0.7; sm_ = np.copy(e)
for i in range(1, nf): sm_[i] = max(e[i], sm_[i - 1] * 0.55)
json.dump(dict(dur=D, fps=FPS, frames=int(round(D * FPS)), lines=lines, events={a: round(b, 3) for a, b in ev.items()}, mouth=[round(float(x), 3) for x in sm_]), open(out + '/timing.json', 'w'), indent=0)
print('duration', D, 'frames', int(round(D * FPS)), 'loudness', round(meter.integrated_loudness(mixm), 1), 'peak', round(float(np.max(np.abs(st))), 2))
for l in lines: print(l['t0'], l['t1'], l['who'], '|', l['text'])
print(ev)
