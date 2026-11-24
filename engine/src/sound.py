"""Reaction sounds, a rhythmic bed and the mix for "The night one man doubted the machine". Everything is synthesized here, no samples.
usage: sound.py <voice.wav> <info.json> <outdir> <name>"""
import os, sys, json, numpy as np, soundfile as sf
from scipy import signal
from scipy.ndimage import minimum_filter1d, uniform_filter1d
import pyloudnorm as pyln
voice_path, info_path, outdir, name = sys.argv[1:5]
SR = 48000
info = json.load(open(info_path)); DUR = info['dur']; N = int(round(DUR * SR))
rng = np.random.default_rng(7)


def t_(n): return np.arange(n) / SR
def dec(n, tau): return np.exp(-t_(n) / tau)
def band(x, lo, hi, order=2): return signal.sosfilt(signal.butter(order, [lo, hi], btype='band', fs=SR, output='sos'), x)
def noise(n): return rng.standard_normal(n)
def fade(x, a=0.002, r=0.004):
    n = len(x); na, nr = min(n // 2, int(a * SR)), min(n // 2, int(r * SR)); y = x.copy()
    if na: y[:na] *= np.linspace(0, 1, na)
    if nr: y[-nr:] *= np.linspace(1, 0, nr)
    return y
def sweep(n, f0, f1, tsw):                      # sine whose pitch glides from f0 to f1 during tsw seconds
    t = t_(n); f = f1 + (f0 - f1) * np.exp(-t / (tsw / 3)); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def peak(x, db): return x * (10 ** (db / 20) / (np.abs(x).max() + 1e-12))


def tap():
    n = int(0.06 * SR); return peak(fade(band(noise(n), 1800, 6000) * dec(n, 0.006) * 0.5 + np.sin(2 * np.pi * 540 * t_(n)) * dec(n, 0.012)), -31)
def pop(f0=300, f1=660):
    n = int(0.14 * SR); return peak(fade(sweep(n, f0, f1, 0.05) * dec(n, 0.03) + band(noise(n), 2000, 7000) * dec(n, 0.002) * 0.25), -24)
def slap(big=False):
    n = int((0.4 if big else 0.28) * SR)
    x = band(noise(n), 220, 5200) * dec(n, 0.034 if big else 0.022) * 0.42 + sweep(n, 150 if big else 130, 58 if big else 72, 0.06) * dec(n, 0.075 if big else 0.045)
    return peak(fade(x), -15 if big else -19)
def swipe(d):
    n = int(max(0.15, d) * SR); u = np.linspace(0, 1, n); e = np.sin(np.pi * u) ** 0.7
    return peak(fade((band(noise(n), 900, 2600) * (1 - u) + band(noise(n), 2600, 7500) * u) * e, 0.01, 0.02), -29)
def poof():
    n = int(0.16 * SR); a = np.minimum(1, t_(n) / 0.005) * dec(n, 0.035)
    return peak(fade(band(noise(n), 1200, 5200) * a * 0.6 + sweep(n, 950, 380, 0.05) * dec(n, 0.03) * 0.35), -27)
def roll(d):
    n = int((d + 0.05) * SR); x = np.zeros(n); t = 0.0
    while t < d:
        u = t / d; m = int(0.012 * SR); i = int(t * SR)
        c = band(noise(m), 1500, 5200) * dec(m, 0.0012) * 0.6 + np.sin(2 * np.pi * (1900 - 1200 * u) * t_(m)) * dec(m, 0.004) * 0.5
        x[i:i + m] += c[:max(0, min(m, n - i))]; t += 1 / (36 - 20 * u)
    return peak(x, -30)
def rollup(d):
    n = int((d + 0.05) * SR); x = np.zeros(n); t = 0.0
    while t < d:
        u = t / d; m = int(0.012 * SR); i = int(t * SR)
        c = band(noise(m), 1500, 5200) * dec(m, 0.0012) * 0.6 + np.sin(2 * np.pi * (700 + 1300 * u) * t_(m)) * dec(m, 0.004) * 0.5
        x[i:i + m] += c[:max(0, min(m, n - i))]; t += 1 / (16 + 22 * u)
    return peak(x, -30)
def ding():
    a, b = int(0.10 * SR), int(0.7 * SR)
    x = np.r_[fade(np.sin(2 * np.pi * 523.25 * t_(a)) * dec(a, 0.06)), fade((np.sin(2 * np.pi * 783.99 * t_(b)) + 0.3 * np.sin(2 * np.pi * 1567.98 * t_(b))) * dec(b, 0.22))]
    return peak(x, -21)
def zero():
    a, b = int(0.10 * SR), int(0.42 * SR)
    x = np.r_[fade(np.sin(2 * np.pi * 392 * t_(a)) * dec(a, 0.06)), fade((np.sin(2 * np.pi * 261.6 * t_(b)) + 0.3 * np.sin(2 * np.pi * 523.2 * t_(b))) * dec(b, 0.13))]
    return peak(x, -21)
def whoosh(d):
    n = int(max(0.2, d + 0.12) * SR); u = np.linspace(0, 1, n); x = noise(n); y = np.zeros(n)
    fc = 350 + 2600 * np.sin(np.pi * u) ** 1.3; lp = bp = 0.0; q = 0.75                     # state-variable band-pass with a moving centre
    for i in range(n):
        f = 2 * np.sin(np.pi * fc[i] / SR); hp = x[i] - lp - q * bp; bp += f * hp; lp += f * bp; y[i] = bp
    return peak(fade(y * np.sin(np.pi * u) ** 1.6, 0.02, 0.04), -21)
def scratch(d, write=False):
    n = int(max(0.1, d) * SR); t = t_(n); e = np.minimum(1, t / 0.012) * np.minimum(1, (t[-1] - t) / 0.03 + 1e-3)
    if write:
        am = 0.35 + 0.65 * np.abs(np.sin(2 * np.pi * 6.5 * t + rng.uniform(0, 6))) * (0.6 + 0.4 * np.sin(2 * np.pi * 17 * t + rng.uniform(0, 6)))
        return peak(fade(band(noise(n), 2200, 7500) * am * e), -31)
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 23 * t + rng.uniform(0, 6))
    return peak(fade(band(noise(n), 2600, 8500) * am * e), -28)
def stamp():
    n = int(0.5 * SR)
    x = sweep(n, 150, 46, 0.07) * dec(n, 0.085) + band(noise(n), 180, 3200) * dec(n, 0.018) * 0.36 + np.sin(2 * np.pi * 720 * t_(n)) * dec(n, 0.011) * 0.22
    return peak(fade(x), -12.5)
def pin():
    n = int(0.9 * SR); t = t_(n); k = np.sin(2 * np.pi * 1150 * t) * dec(n, 0.009) * 0.5 + np.sin(2 * np.pi * 185 * t) * dec(n, 0.03) * 0.6
    d0 = int(0.02 * SR); ding = np.zeros(n); m = n - d0
    ding[d0:] = (np.sin(2 * np.pi * 1318.5 * t_(m)) + 0.32 * np.sin(2 * np.pi * 2637 * t_(m)) + 0.1 * np.sin(2 * np.pi * 3955 * t_(m))) * dec(m, 0.28) * 0.3
    return peak(fade(k + ding, 0.001, 0.05), -19)

def tick(alt=False):
    n = int(0.05 * SR); f = 1500 if alt else 1900
    return peak(fade(band(noise(n), 2500, 7000) * dec(n, 0.0025) * 0.7 + np.sin(2 * np.pi * f * t_(n)) * dec(n, 0.007)), -31)
def beep(i=0):
    n = int(0.11 * SR); f = 880 * (1 + 0.06 * i); e = np.minimum(1, t_(n) / 0.004) * np.minimum(1, (t_(n)[-1] - t_(n)) / 0.03)
    return peak((np.sin(2 * np.pi * f * t_(n)) + 0.25 * np.sin(2 * np.pi * 2 * f * t_(n))) * e, -25)
def alarm():
    out = []
    for f in (620, 470):
        n = int(0.2 * SR); t = t_(n); e = np.minimum(1, t / 0.006) * np.minimum(1, (t[-1] - t) / 0.02)
        x = sum(np.sin(2 * np.pi * f * k * t) / k for k in (1, 3, 5, 7)); out.append(x * e)
    x = np.concatenate(out); x = signal.sosfilt(signal.butter(2, 3200, fs=SR, output='sos'), x)
    return peak(fade(x), -17)
def siren(d):
    n = int(d * SR); u = np.linspace(0, 1, n); f = 520 + 520 * np.sin(np.pi * np.minimum(1, u * 1.25)) ** 1.5 + 12 * np.sin(2 * np.pi * 6 * u * d)
    ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    e = np.sin(np.pi * u ** 0.75) ** 1.4
    return peak(fade(signal.sosfilt(signal.butter(2, 2600, fs=SR, output='sos'), x) * e, 0.02, 0.05), -22)
def buzz(d):
    n = int(max(0.15, d) * SR); t = t_(n); x = sum(np.sin(2 * np.pi * 100 * k * t) / k for k in range(1, 12)) + 0.6 * band(noise(n), 1800, 5200)
    am = 0.55 + 0.45 * (np.sin(2 * np.pi * 31 * t) > 0) * (0.5 + 0.5 * np.sin(2 * np.pi * 7.3 * t))
    return peak(fade(x * am, 0.01, 0.03), -29)
def click():
    n = int(0.12 * SR); x = np.zeros(n)
    for t0, a in ((0.0, 1.0), (0.045, 0.7)):
        m = int(0.03 * SR); i = int(t0 * SR); x[i:i + m] += (band(noise(m), 900, 4200) * dec(m, 0.004) + np.sin(2 * np.pi * 330 * t_(m)) * dec(m, 0.01) * 0.6) * a
    return peak(fade(x), -24)
def thud():
    n = int(0.5 * SR); x = sweep(n, 95, 44, 0.09) * dec(n, 0.13) + signal.sosfilt(signal.butter(2, 500, fs=SR, output='sos'), noise(n)) * dec(n, 0.03) * 0.3
    return peak(fade(x), -17)


sfx = np.zeros((N + SR, 2))
def put(x, t, pan=0.0):
    i = int(round(t * SR)); x = x[:max(0, len(sfx) - i)]
    sfx[i:i + len(x), 0] += x * np.sqrt(0.5 * (1 - pan)) * 1.414; sfx[i:i + len(x), 1] += x * np.sqrt(0.5 * (1 + pan)) * 1.414
pans = [-0.25, 0.2, -0.1, 0.28, 0.0, -0.2, 0.12]; counts = {}
for k, e in enumerate(info['events']):
    ty, t, d = e['type'], e['t'], e['d']; counts[ty] = counts.get(ty, 0) + 1; pan = pans[k % len(pans)]
    if ty == 'tap': put(tap(), t, pan)
    elif ty == 'pop': put(pop(280 + 40 * (counts[ty] % 4), 620 + 50 * (counts[ty] % 3)), t, pan)
    elif ty == 'slap': put(slap(), t - 0.004, pan * 0.5)
    elif ty == 'slapbig': put(slap(True), t - 0.004, 0)
    elif ty == 'swipe': put(swipe(d), t, pan)
    elif ty == 'poof': put(poof(), t, pan)
    elif ty == 'roll': put(roll(d), t, 0.15)
    elif ty == 'zero': put(zero(), t, 0.15)
    elif ty == 'rollup': put(rollup(d), t, 0.0)
    elif ty == 'ding': put(ding(), t, 0.0)
    elif ty == 'whoosh': put(whoosh(d), t - 0.06, 0)
    elif ty == 'scratch': put(scratch(d), t, pan)
    elif ty == 'write': put(scratch(d, True), t, pan)
    elif ty == 'flick': put(peak(whoosh(0.1), -27), t - 0.03, -0.2)
    elif ty == 'stamp': put(stamp(), t - 0.004, 0.1)
    elif ty == 'pin': put(pin(), t - 0.003, 0)
    elif ty == 'tick': put(tick(counts[ty] % 2 == 0), t, 0.1 if counts[ty] % 2 else -0.1)
    elif ty == 'beep': put(beep(int(d)), t, pan)
    elif ty == 'alarm': put(alarm(), t, 0)
    elif ty == 'siren': put(siren(d), t, -0.15)
    elif ty == 'buzz': put(buzz(d), t, 0.1)
    elif ty == 'click': put(click(), t, pan)
    elif ty == 'thud': put(thud(), t, 0)
    elif ty == 'blink': put(peak(tap(), -34), t, pan)
    else: raise SystemExit('unknown sound ' + ty)
sfx = sfx[:N] * 10 ** (-1.5 / 20)

# ---- bed. Two parts. Part A (D minor, tense) runs until the word "nothing"; then a short silence; part B (F major, lighter) runs to the
# last line, which gets one held D major chord. Each part has sections: 'pulse' (kick and hat), 'quiet' (pad, a few hats), 'heart'
# (the wait: a heartbeat that speeds up over a low drone), 'pad' (pad only). ----
BPM = 96.0; beat = 60 / BPM; bar = 4 * beat; bed = np.zeros((N + SR, 2)); C = info['cues']
def add(x, t, gl=1.0, gr=1.0):
    i = int(round(t * SR))
    if i >= len(bed) or i < 0: return
    x = x[:len(bed) - i]; bed[i:i + len(x), 0] += x * gl; bed[i:i + len(x), 1] += x * gr
def midi(m): return 440 * 2 ** ((m - 69) / 12)
nk = int(0.3 * SR); kick = fade(sweep(nk, 95, 52, 0.05) * dec(nk, 0.085)) * 0.5
nh = int(0.05 * SR); hat = fade(band(noise(nh), 7000, 11500) * dec(nh, 0.011)) * 0.05
t_last = C['follow']; t_wide = C['lastScene']
SECT = [(max(0.0, C[k] - 0.1), 'pulse' if i % 2 == 0 else 'low') for i, k in enumerate(sorted([k for k in C if k.startswith('sc') and k[2:].isdigit()], key=lambda k: int(k[2:])))]
SECT[0] = (0, 'pulse')
def mode(t):
    m = 'low'
    for t0, k in SECT:
        if t >= t0: m = k
    return m
def pulse_track(t_start, t_stop):
    b = 0
    while t_start + b * beat < t_stop:
        t0 = t_start + b * beat; m = mode(t0)
        if m == 'pulse':
            if b % 2 == 0: add(kick, t0)
            add(hat, t0 + beat / 2, 0.8, 1.0)
            if b % 4 == 3: add(hat * 0.6, t0 + beat * 0.75, 1.0, 0.7)
        elif m == 'low':
            if b % 4 == 0: add(kick * 0.9, t0)
            if b % 4 == 2: add(hat * 0.5, t0 + beat / 2, 0.9, 0.9)
        elif m == 'quiet' and b % 4 == 2: add(hat * 0.5, t0 + beat / 2, 0.9, 0.9)
        b += 1
def pad_track(t_start, t_stop, CH):
    k = 0
    while t_start + k * 2 * bar < t_stop:
        t0 = t_start + k * 2 * bar; span = min(2 * bar, max(0.5, t_stop - t0)); n = int(span * SR) + int(0.4 * SR); t = t_(n); root, chord = CH[k % len(CH)]
        e = np.minimum(1, t / 0.25) * np.minimum(1, (t[-1] - t) / 0.4); thin = 0.45 if mode(t0 + 0.5) == 'heart' else 1.0
        add((np.sin(2 * np.pi * midi(root) * t) + 0.25 * np.sin(2 * np.pi * 2 * midi(root) * t)) * e * 0.20, t0)
        for j, m in enumerate(chord):
            f = midi(m); l = (np.sin(2 * np.pi * f * 0.998 * t) + 0.2 * np.sin(2 * np.pi * 2 * f * t)) * e; r = (np.sin(2 * np.pi * f * 1.002 * t + 1.0) + 0.2 * np.sin(2 * np.pi * 2 * f * t + 0.5)) * e
            lfo = 0.8 + 0.2 * np.sin(2 * np.pi * 0.23 * t + j); add(l * lfo * 0.022 * thin, t0, 1, 0); add(r * lfo * 0.022 * thin, t0, 0, 1)
        k += 1
CH_A = [(38, [50, 53, 57, 60, 64]), (34, [50, 53, 57, 58, 65]), (31, [50, 53, 55, 58, 62]), (33, [52, 55, 57, 62, 64])]
CH_B = [(41, [53, 57, 60, 64, 67]), (36, [52, 55, 60, 62, 67]), (38, [50, 53, 57, 60, 64]), (34, [50, 53, 57, 58, 65])]
pulse_track(0, t_last); pad_track(0, t_last, CH_A)
# last chord: D major with an added ninth, held to the end
n = int((DUR - t_last + 0.2) * SR); t = t_(n); e = np.minimum(1, t / 0.5) * np.minimum(1, np.maximum(0, (DUR - t_last - t) / 1.6))
add((np.sin(2 * np.pi * midi(38) * t) + 0.25 * np.sin(2 * np.pi * midi(50) * t)) * e * 0.22, t_last)
for j, m in enumerate([50, 53, 57, 62, 65, 69]):
    f = midi(m); add((np.sin(2 * np.pi * f * 0.998 * t) + 0.2 * np.sin(2 * np.pi * 2 * f * t)) * e * 0.024, t_last, 1, 0); add((np.sin(2 * np.pi * f * 1.002 * t + 1) + 0.2 * np.sin(2 * np.pi * 2 * f * t)) * e * 0.024, t_last, 0, 1)
bed = bed[:N]; fi, fo = int(0.25 * SR), int(0.5 * SR); bed[:fi] *= np.linspace(0, 1, fi)[:, None]; bed[-fo:] *= np.linspace(1, 0, fo)[:, None]

# ---- mix ----
assert os.path.abspath(voice_path) != os.path.abspath(f'{outdir}/{name}_voice.wav'), 'give the narration file, not the voice stem this script writes'
voice, sr = sf.read(voice_path, dtype='float64'); assert sr == SR
if voice.ndim > 1: voice = voice.mean(axis=1)
voice = np.r_[voice, np.zeros(max(0, N - len(voice)))][:N]
meter = pyln.Meter(SR); L = lambda x: float(meter.integrated_loudness(x))
v2 = np.stack([voice, voice], 1) * 10 ** (-3 / 20)
bed = bed * 10 ** ((-28.5 - L(bed)) / 20)
env = np.sqrt(signal.sosfiltfilt(signal.butter(2, 8, fs=SR, output='sos'), voice ** 2).clip(0))
kk = np.clip(env / 0.02, 0, 1); kk = signal.sosfiltfilt(signal.butter(1, 2.5, fs=SR, output='sos'), kk).clip(0, 1)
DUCK = -5.0; duck = 10 ** ((DUCK * kk) / 20)
mix = v2 + bed * duck[:, None] + sfx
g = 10 ** ((-14.0 - L(mix)) / 20); mix *= g
ceil = 10 ** (-3.0 / 20); pk = np.abs(mix).max(1); win = int(0.004 * SR)
need = np.minimum(1.0, ceil / np.maximum(pk, 1e-9)); gr = uniform_filter1d(minimum_filter1d(need, 2 * win + 1), win)
mix = mix * gr[:, None]
g2 = 10 ** ((-14.0 - L(mix)) / 20)                # the limiter takes a little loudness away, give it back once
if abs(20 * np.log10(g2)) > 0.1:
    mix *= g2; pk = np.abs(mix).max(1); need = np.minimum(1.0, ceil / np.maximum(pk, 1e-9)); gr2 = uniform_filter1d(minimum_filter1d(need, 2 * win + 1), win); mix = mix * gr2[:, None]; g *= g2
tp = float(np.abs(signal.resample_poly(mix, 4, 1, axis=0)).max()); sp = kk > 0.5; bg = (bed * duck[:, None] + sfx) * g
rep = dict(voice=name, duration_s=round(N / SR, 3), integrated_lufs=round(L(mix), 2), true_peak_dbtp=round(20 * np.log10(tp), 2), sample_peak_dbfs=round(float(20 * np.log10(np.abs(mix).max())), 2),
           voice_lufs_in_mix=round(L(v2 * g), 2), bed_lufs_before_ducking=round(L(bed * g), 2), duck_db=DUCK, effects_peak_dbfs=round(float(20 * np.log10(np.abs(sfx * g).max() + 1e-12)), 2),
           max_limiter_reduction_db=round(float(20 * np.log10(gr.min())), 2), voice_minus_background_db_during_speech=round(float(20 * np.log10(np.sqrt(np.mean((v2 * g)[sp] ** 2)) / (np.sqrt(np.mean(bg[sp] ** 2)) + 1e-9))), 1),
           events=len(info['events']), event_types=counts)
sf.write(f'{outdir}/{name}_mix.wav', mix, SR, subtype='PCM_24'); sf.write(f'{outdir}/{name}_effects.wav', sfx * g, SR, subtype='PCM_24'); sf.write(f'{outdir}/{name}_bed.wav', bed * g, SR, subtype='PCM_24')
sf.write(f'{outdir}/{name}_voice.wav', v2 * g, SR, subtype='PCM_24')
json.dump(rep, open(f'{outdir}/{name}_mix_report.json', 'w'), indent=1); print(json.dumps(rep))
