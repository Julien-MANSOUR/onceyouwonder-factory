"""Sound for the 3D test, all synthesized here: room hum, soft pad, the signal pips, a rising tone, a low hit. usage: python3 sound.py out.wav"""
import numpy as np, sys, wave
SR = 48000; D = 10.0; t = np.arange(int(SR * D)) / SR; rng = np.random.default_rng(3)
def env(a, b, f=0.05): return np.clip((t - a) / f, 0, 1) * np.clip((b - t) / f, 0, 1)
hum = 0.035 * (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 110.3 * t)) * (1 - 0.4 * np.clip((t - 3) / 1, 0, 1))
air = np.convolve(rng.standard_normal(t.size), np.ones(200) / 200, 'same') * 0.25
pad = sum(np.sin(2 * np.pi * f * t + i) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t + i)) for i, f in enumerate((146.8, 220.0, 293.7))) * 0.018 * np.clip(t / 2, 0, 1) * (1 - 0.6 * np.clip((t - 3) / 0.5, 0, 1))
pips = np.zeros_like(t)
k = 0
while 3.0 + k * 0.8 < 9.8:
    for j, dt in enumerate((0.0, 0.11, 0.22)):
        a = 3.0 + k * 0.8 + dt; pips += np.sin(2 * np.pi * (1320 if j != 1 else 1760) * t) * env(a, a + 0.06, 0.008) * 0.16
    k += 1
ten = (np.sin(2 * np.pi * 73.4 * t) + 0.6 * np.sin(2 * np.pi * 77.8 * t) + 0.4 * np.sin(2 * np.pi * 146.8 * t)) * 0.06 * np.clip((t - 3) / 5.5, 0, 1) ** 1.5
rise = np.sin(2 * np.pi * np.cumsum(200 + 500 * np.clip((t - 6.5) / 2.2, 0, 1) ** 2) / SR) * 0.035 * env(6.5, 8.75, 0.3)
hit = np.sin(2 * np.pi * 48 * t) * np.exp(-np.clip(t - 8.75, 0, None) * 2.2) * (t >= 8.75) * 0.5 + np.sin(2 * np.pi * 52 * t) * np.exp(-np.clip(t - 3.3, 0, None) * 4) * (t >= 3.3) * 0.3
x = hum + air + pad + pips + ten + rise + hit
x *= np.clip(t / 0.3, 0, 1) * np.clip((D - t) / 0.4, 0, 1); x = np.tanh(x * 1.6) * 0.8
st = np.stack([x, np.roll(x, 90)], 1)
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
