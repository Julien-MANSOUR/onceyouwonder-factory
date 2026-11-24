"""Shared helpers: Kokoro synthesis, trimming, resampling, loudness, simple analysis."""
import re
import numpy as np
from scipy import signal

SR_OUT = 48000


def load_kokoro(model_path, voices_path):
    from kokoro_onnx import Kokoro
    return Kokoro(model_path, voices_path)


def trim(x, sr, thresh_db=-42.0, pad=0.03):
    """Trim leading/trailing silence relative to peak; keep a little padding; short fades."""
    x = np.asarray(x, dtype=np.float32)
    peak = float(np.abs(x).max()) + 1e-9
    thr = peak * 10 ** (thresh_db / 20.0)
    win = int(0.01 * sr)
    env = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, mode="same"))
    idx = np.where(env > thr)[0]
    if len(idx) == 0:
        return x
    a = max(0, idx[0] - int(pad * sr))
    b = min(len(x), idx[-1] + int((pad + 0.05) * sr))
    y = x[a:b].copy()
    f = int(0.008 * sr)
    if len(y) > 2 * f:
        y[:f] *= np.linspace(0, 1, f)
        y[-f:] *= np.linspace(1, 0, f)
    return y


def synth(kokoro, text, voice, speed=1.0, lang="en-us"):
    s, sr = kokoro.create(text, voice=voice, speed=speed, lang=lang)
    s = trim(s, sr)
    if sr != SR_OUT:
        s = signal.resample_poly(s, SR_OUT, sr).astype(np.float32)
    return s


def highpass(x, sr=SR_OUT, fc=70.0):
    sos = signal.butter(2, fc, btype="highpass", fs=sr, output="sos")
    return signal.sosfiltfilt(sos, x).astype(np.float32)


def lufs(x, sr=SR_OUT):
    import pyloudnorm as pyln
    meter = pyln.Meter(sr)
    return float(meter.integrated_loudness(x.astype(np.float64)))


def normalize_lufs(x, target, sr=SR_OUT, peak_ceiling_db=-1.5):
    g = 10 ** ((target - lufs(x, sr)) / 20.0)
    y = x * g
    ceil = 10 ** (peak_ceiling_db / 20.0)
    pk = float(np.abs(y).max())
    if pk > ceil:  # soft-knee safety: tanh-style limiting only above the ceiling region
        y = np.where(np.abs(y) > 0.8 * ceil,
                     np.sign(y) * (0.8 * ceil + (ceil - 0.8 * ceil) * np.tanh((np.abs(y) - 0.8 * ceil) / (ceil - 0.8 * ceil))),
                     y)
    return y.astype(np.float32)


def norm_words(text):
    t = text.lower().replace("’", "'")
    t = re.sub(r"[^a-z0-9' -]", " ", t)
    t = t.replace("-", " ")
    return [w.strip("'") for w in t.split() if w.strip("'")]


def f0_stats(x, sr=SR_OUT):
    """Rough autocorrelation pitch tracker. Returns median Hz and 10-90 percentile range in semitones."""
    x = signal.resample_poly(x, 1, 3)  # 16 kHz
    sr = sr // 3
    frame, hop = int(0.04 * sr), int(0.01 * sr)
    f0s = []
    lo, hi = int(sr / 400), int(sr / 60)
    for i in range(0, len(x) - frame, hop):
        fr = x[i:i + frame] * np.hanning(frame)
        e = float(np.sum(fr ** 2))
        if e < 1e-4:
            continue
        ac = np.correlate(fr, fr, mode="full")[frame - 1:]
        ac /= ac[0] + 1e-9
        seg = ac[lo:hi]
        k = int(np.argmax(seg))
        if seg[k] > 0.45:
            f0s.append(sr / (k + lo))
    if len(f0s) < 10:
        return 0.0, 0.0
    f0s = np.array(f0s)
    p10, p50, p90 = np.percentile(f0s, [10, 50, 90])
    return float(p50), float(12 * np.log2(p90 / p10))


def spectral_centroid(x, sr=SR_OUT):
    f, pxx = signal.welch(x, sr, nperseg=4096)
    return float(np.sum(f * pxx) / (np.sum(pxx) + 1e-12))
