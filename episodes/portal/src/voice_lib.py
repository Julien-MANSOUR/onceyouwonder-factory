# Shared helpers for the style test: speech runs, word timing, loudness.
import re, json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, sosfilt, resample_poly
import pyloudnorm as pyln

SR = 48000


def read_mono(path):
    x, sr = sf.read(path, dtype='float64')
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        x = resample_poly(x, SR, sr)
    return x


def env_db(x, sr=SR, hop=0.010, win=0.020):
    sos = butter(4, [100, 8000], btype='band', fs=sr, output='sos')
    y = sosfiltfilt(sos, x)
    h, w = int(sr * hop), int(sr * win)
    n = max(1, (len(y) - w) // h)
    e = np.array([np.sqrt(np.mean(y[i * h:i * h + w] ** 2) + 1e-14) for i in range(n)])
    return 20 * np.log10(e + 1e-10)


def speech_runs(x, sr=SR, min_gap=0.12, min_run=0.05):
    """Speech runs as [start_s, end_s], from a level envelope (10 ms steps)."""
    db = env_db(x, sr)
    floor, top = np.percentile(db, 8), np.percentile(db, 97)
    thr = max(floor + 14, top - 38)
    sp = db > thr

    def runs(mask):
        out, i = [], 0
        while i < len(mask):
            j = i
            while j < len(mask) and mask[j] == mask[i]:
                j += 1
            out.append((bool(mask[i]), i, j)); i = j
        return out
    for on, a, b in runs(sp):
        if not on and (b - a) * 0.01 < min_gap and a > 0 and b < len(sp):
            sp[a:b] = True
    for on, a, b in runs(sp):
        if on and (b - a) * 0.01 < min_run:
            sp[a:b] = False
    return [[a * 0.01, b * 0.01] for on, a, b in runs(sp) if on], float(floor), float(thr)


def lufs(x, sr=SR):
    return float(pyln.Meter(sr).integrated_loudness(x))


def true_peak_db(x, sr=SR):
    y = resample_poly(x, 4, 1)
    return float(20 * np.log10(np.abs(y).max() + 1e-12))


def norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))


def align_words(script_words, asr_words):
    """Match script words to recognised words (which may split or mishear a word).
    Returns a list of (script_word, start_s, heard_text, exact_bool)."""
    out, j, n = [], 0, len(asr_words)
    for i, w in enumerate(script_words):
        nw = norm(w)
        if j >= n:
            out.append((w, None, '', False)); continue
        a0 = norm(asr_words[j][0])
        if a0 == nw:
            out.append((w, asr_words[j][1], asr_words[j][0], True)); j += 1; continue
        joined, k = a0, j + 1
        hit = False
        while k < n and len(joined) < len(nw) + 2 and k - j < 3:      # one word heard as two or three
            joined += norm(asr_words[k][0])
            if joined == nw:
                out.append((w, asr_words[j][1], ' '.join(a[0] for a in asr_words[j:k + 1]), True)); j = k + 1; hit = True; break
            k += 1
        if hit:
            continue
        nxt = norm(script_words[i + 1]) if i + 1 < len(script_words) else None
        if nxt is not None and a0 == nxt:                              # word missing in the recognition
            out.append((w, None, '', False)); continue
        out.append((w, asr_words[j][1], asr_words[j][0], False)); j += 1   # misheard word
    return out


def build_timing(lines, x, asr_words, sr=SR, shift=0.04):
    """lines: [{'id','text'}]. Word starts from recognition, snapped to speech-run starts where a run begins."""
    runs, floor, thr = speech_runs(x, sr)
    # audible start of each run: where the level first comes within 15 dB of the first syllable's peak
    db5 = env_db(x, sr, hop=0.005, win=0.015)
    hits = []
    for r0, r1 in runs:
        seg = db5[int(r0 / 0.005):max(int(r0 / 0.005) + 2, int(r1 / 0.005))]
        pk = seg[:70].max()
        hits.append(max(r0, r0 + int(np.argmax(seg > pk - 15)) * 0.005 - 0.02))
    flat = [(li, w) for li, L in enumerate(lines) for w in L['text'].split()]
    al = align_words([w for _, w in flat], asr_words)
    starts = []
    for (li, w), (_, st, heard, ok) in zip(flat, al):
        starts.append(st)
    # fill missing starts by interpolation
    for i, s in enumerate(starts):
        if s is None:
            p = next((starts[k] for k in range(i - 1, -1, -1) if starts[k] is not None), 0.0)
            q = next((starts[k] for k in range(i + 1, len(starts)) if starts[k] is not None), p + 0.6)
            starts[i] = (p + q) / 2
    starts = [s + shift for s in starts]
    # snap: the first word that falls in each run takes the run start
    used = set()
    for (r0, r1), hit in zip(runs, hits):
        cand = [i for i, s in enumerate(starts) if r0 - 0.25 <= s <= r1 and i not in used]
        if cand:
            i0 = min(cand, key=lambda i: starts[i])
            starts[i0] = hit; used.add(i0)
    for i in range(1, len(starts)):                                   # keep order
        if starts[i] <= starts[i - 1] + 0.05:
            starts[i] = starts[i - 1] + 0.05

    def run_end(t):
        for r0, r1 in runs:
            if r0 - 0.02 <= t <= r1:
                return r1
        return t + 0.4
    out_lines, k = [], 0
    for li, L in enumerate(lines):
        ws = []
        for w in L['text'].split():
            s = starts[k]; nxt = starts[k + 1] if k + 1 < len(starts) else None
            e = run_end(s)
            if nxt is not None and nxt < e:
                e = nxt
            ws.append({'w': w, 's': round(s, 3), 'e': round(max(e, s + 0.08), 3), 'heard': al[k][2], 'ok': bool(al[k][3])})
            k += 1
        out_lines.append({'id': L['id'], 'text': L['text'], 'start': ws[0]['s'], 'end': ws[-1]['e'], 'words': ws})
    return {'lines': out_lines, 'runs': [[round(a, 3), round(b, 3)] for a, b in runs], 'floor_db': floor, 'thr_db': thr,
            'duration': round(len(x) / sr, 3)}


LINES = [
    {'id': 'l1', 'text': 'What if every ant on Earth disappeared tonight?'},
    {'id': 'l2', 'text': "You'd expect a quieter picnic."},
    {'id': 'l3', 'text': 'The evidence points somewhere stranger.'},
    {'id': 'l4', 'text': 'Drier fields. Wildflowers nobody plants. And lions changing what they hunt.'},
    {'id': 'l5', 'text': 'Yes, lions.'},
    {'id': 'l6', 'text': 'Start in Kenya.'},
]
# caption phrasing: word counts per caption, per line (a slash in the text marks a line break)
CAPS = {
    'l1': ['What if every ant on Earth', 'disappeared tonight?'],
    'l2': ["You'd expect a quieter picnic."],
    'l3': ['The evidence points', 'somewhere stranger.'],
    'l4': ['Drier fields.', 'Wildflowers nobody plants.', 'And lions changing/what they hunt.'],
    'l5': ['Yes, lions.'],
    'l6': ['Start in Kenya.'],
}


def build_captions(timing, hold=0.30, lead=0.03, gap=0.03):
    caps = []
    for L in timing['lines']:
        ws, k = L['words'], 0
        for phrase in CAPS[L['id']]:
            lines_txt = phrase.split('/')
            n = len(phrase.replace('/', ' ').split())
            seg = ws[k:k + n]; k += n
            # words with their line index
            words, wi = [], 0
            for ln, lt in enumerate(lines_txt):
                for w in lt.split():
                    words.append({'w': w, 's': seg[wi]['s'], 'e': seg[wi]['e'], 'line': ln}); wi += 1
            caps.append({'start': round(seg[0]['s'] - lead, 3), 'end': round(seg[-1]['e'] + hold, 3), 'lines': lines_txt, 'words': words})
        assert k == len(ws), (L['id'], k, len(ws))
    for a, b in zip(caps, caps[1:]):
        if a['end'] > b['start'] - gap:
            a['end'] = round(b['start'] - gap, 3)
    return caps


def finish(path_in, path_out, target=-16.0, limit_db=-2.0):
    """Same finishing chain for every voice: gentle compression, loudness, limiter."""
    import subprocess, os
    tmp = path_out + '.tmp.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path_in, '-af', 'acompressor=threshold=-24dB:ratio=2.5:attack=8:release=160:knee=4:makeup=1', '-c:a', 'pcm_s24le', tmp], check=True)
    y = read_mono(tmp)
    for _ in range(4):
        y = y * 10 ** ((target - lufs(y)) / 20)
        sf.write(tmp, y, SR, subtype='PCM_24')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', f'alimiter=limit={limit_db}dB:level=false:attack=3:release=60', '-c:a', 'pcm_s24le', path_out], check=True)
        y = read_mono(path_out)
        if abs(lufs(y) - target) < 0.15:
            break
    os.remove(tmp)
    sf.write(path_out, y, SR, subtype='PCM_24')
    return y
