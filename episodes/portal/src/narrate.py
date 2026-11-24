"""Narration for version 3: one synthesis per spoken phrase (Kokoro-82M), pauses from the script, fitted so that speech ends on target.
Then word times from speech recognition of each phrase, captions with word times, SRT and VTT.
usage: narrate_v3.py <kokoro.onnx> <voices.bin> <asr_dir> <script.json> <out_dir> <target_end_s> <start_speed> [<film_duration_s>]"""
import sys, json, re, numpy as np, soundfile as sf
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_lib as V, tts_lib as T, asr_lib as A
model, voices, asr_dir, script_p, outdir, target_end, speed0 = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], float(sys.argv[6]), float(sys.argv[7])
FILM = float(sys.argv[8]) if len(sys.argv) > 8 else 180.0
SR = V.SR; LEAD = 0.32
sc = json.load(open(script_p)); P = sc['phrases']; voice = sc['voice']; lang = 'en-gb' if voice[0] == 'b' else 'en-us'
k = T.load_kokoro(model, voices); rec = A.load(asr_dir)


def synth_all(speed):
    out = []
    for p in P:
        s = T.synth(k, p.get('say', p['text']), voice, speed * p.get('speed', 1.0), lang).astype(np.float64)
        n = int(0.006 * SR); s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n)
        out.append(s)
    return out


gaps = np.array([p['gap'] for p in P[:-1]])
speed = speed0
for it in range(3):
    clips = synth_all(speed); speech = sum(len(c) for c in clips) / SR
    need_pause = target_end - LEAD - speech; pscale = need_pause / gaps.sum()
    print(f'pass {it}: speed {speed:.4f}  speech {speech:.2f} s  pause scale needed {pscale:.3f}', flush=True)
    if 0.90 <= pscale <= 1.10:
        break
    speed = speed * speech / (target_end - LEAD - gaps.sum())            # aim for pause scale 1.0
pscale = float(np.clip(pscale, 0.85, 1.15))

# assemble
x = np.zeros(int(round(FILM * SR))); pos = int(LEAD * SR); spans = []
for i, c in enumerate(clips):
    x[pos:pos + len(c)] += c; spans.append((pos, pos + len(c))); pos += len(c)
    if i < len(gaps):
        pos += int(round(gaps[i] * pscale * SR))
speech_end = spans[-1][1] / SR
x = T.highpass(x.astype(np.float32)).astype(np.float64)
sf.write(f'{outdir}/narration_edit.wav', x, SR, subtype='PCM_24')
y = V.finish(f'{outdir}/narration_edit.wav', f'{outdir}/narration.wav')

# word times: recognise each phrase on its own, then place the words on the film timeline
NUM = {'26': ['twenty-sixth'], '1983': ['nineteen', 'eighty-three'], '269': ['two', 'hundred', 'sixty-nine'], '2017': ['twenty', 'seventeen'], '44': ['forty-four'], '23': ['twenty-three'],
       '30': ['thirty'], '50': ['fifty'], '20': ['twenty'], '10': ['ten'], '5': ['five'], '3': ['three'], '2': ['two'], '1': ['one']}


def expand(words):                                   # the recogniser may write numbers as digits
    out = []
    for w, t in words:
        m = re.match(r'^(\d[\d,]*)(?:st|nd|rd|th)?(%?)[.,!?:]*$', w)
        if m and m.group(1).replace(',', '') in NUM:
            parts = NUM[m.group(1).replace(',', '')] + (['percent'] if m.group(2) else [])
            out += [(q, t + 0.22 * j) for j, q in enumerate(parts)]
        else:
            out.append((w, t))
    return out


db5 = V.env_db(x, SR, hop=0.005, win=0.015); lines = []; misses = []
for p, c, (a, b) in zip(P, clips, spans):
    text, words = A.transcribe(rec, c.astype(np.float32), SR); words = expand(words)
    sw = p.get('say', p['text']).split(); al = V.align_words(sw, words); t0, t1 = a / SR, b / SR
    seg = db5[int(t0 / 0.005):int(t1 / 0.005)]; pk = seg[:70].max(); hit = max(t0, t0 + int(np.argmax(seg > pk - 15)) * 0.005 - 0.02)
    st = [None if z[1] is None else t0 + z[1] + 0.03 for z in al]
    for i, s in enumerate(st):                       # fill gaps evenly between known neighbours
        if s is None:
            lo = next((j for j in range(i - 1, -1, -1) if st[j] is not None), None); hi = next((j for j in range(i + 1, len(st)) if st[j] is not None), None)
            pa = st[lo] if lo is not None else t0; pb = st[hi] if hi is not None else t1 - 0.15
            st[i] = pa + (pb - pa) * (i - (lo if lo is not None else -1)) / ((hi if hi is not None else len(st)) - (lo if lo is not None else -1))
    st[0] = hit
    for i in range(1, len(st)):
        st[i] = min(max(st[i], st[i - 1] + 0.06), t1 - 0.05)
    ws = [{'w': w, 's': round(st[i], 3), 'e': round(st[i + 1] if i + 1 < len(st) else t1 - 0.02, 3)} for i, w in enumerate(sw)]
    if 'say' in p:                                   # caption words that stand for several spoken words (numbers)
        g, k0 = [], 0
        for dw, n in zip(p['text'].split(), p['map']): g.append({'w': dw, 's': ws[k0]['s'], 'e': ws[k0 + n - 1]['e']}); k0 += n
        ws = g
    bad = [(z[0], z[2]) for z in al if not z[3]]
    if bad: misses.append((p['id'], bad, text))
    lines.append({'id': p['id'], 'sec': p['sec'], 'text': p['text'], 'start': round(hit, 3), 'end': round(t1 - 0.02, 3), 'words': ws})

# captions
caps = []
for L, p in zip(lines, P):
    ws, kk = L['words'], 0
    for phrase in p.get('caps', p['text']).split('|'):
        lt = phrase.split('/'); n = len(phrase.replace('/', ' ').split()); seg = ws[kk:kk + n]; kk += n; words, wi = [], 0
        for ln, t_ in enumerate(lt):
            for w in t_.split():
                assert w == seg[wi]['w'], (L['id'], w, seg[wi]['w'])
                words.append({'w': w, 's': seg[wi]['s'], 'e': seg[wi]['e'], 'line': ln}); wi += 1
        caps.append({'id': L['id'], 'start': round(seg[0]['s'] - 0.03, 3), 'end': round(seg[-1]['e'] + 0.32, 3), 'lines': lt, 'words': words})
    assert kk == len(ws), (L['id'], kk, len(ws))
for a_, b_ in zip(caps, caps[1:]):
    if a_['end'] > b_['start'] - 0.03: a_['end'] = round(b_['start'] - 0.03, 3)
tm = {'duration': FILM, 'voice': voice, 'speed': round(speed, 4), 'pause_scale': round(pscale, 3), 'speech_end': round(speech_end, 3), 'lines': lines, 'captions': caps}
json.dump(tm, open(f'{outdir}/timing.json', 'w'), indent=1)


def stamp(t, sep):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f'{h:02d}:{m:02d}:{int(s):02d}{sep}{int(round((s - int(s)) * 1000)) % 1000:03d}'


with open(f'{outdir}/captions.srt', 'w') as f:
    for i, c in enumerate(caps, 1): f.write(f"{i}\n{stamp(c['start'], ',')} --> {stamp(c['end'], ',')}\n" + '\n'.join(c['lines']) + '\n\n')
with open(f'{outdir}/captions.vtt', 'w') as f:
    f.write('WEBVTT\n\n')
    for c in caps: f.write(f"{stamp(c['start'], '.')} --> {stamp(c['end'], '.')}\n" + '\n'.join(c['lines']) + '\n\n')

nw = sum(len(L['words']) for L in lines); first = lines[0]['start']; sp = sum(len(c) for c in clips) / SR
durs = [c['end'] - c['start'] for c in caps]; cps = [len(' '.join(c['lines'])) / (c['end'] - c['start']) for c in caps]; longest = max(len(l) for c in caps for l in c['lines'])
med, rng = T.f0_stats(y.astype(np.float32), SR)[:2]
rep = {'voice': voice, 'speed': round(speed, 4), 'pause_scale': round(pscale, 3), 'phrases': len(P), 'words': nw, 'speech_end_s': round(speech_end, 2), 'film_s': FILM,
       'wpm_overall': round(nw / (speech_end - first) * 60, 1), 'wpm_speaking_only': round(nw / sp * 60, 1), 'lufs': round(V.lufs(y), 2), 'true_peak_db': round(V.true_peak_db(y), 2),
       'f0_median_hz': round(float(med), 1), 'f0_range_semitones': round(float(rng), 1), 'captions': len(caps), 'two_line_captions': sum(1 for c in caps if len(c['lines']) == 2),
       'shortest_caption_s': round(min(durs), 2), 'fastest_caption_cps': round(max(cps), 1), 'longest_caption_line_chars': longest,
       'phrases_with_a_word_the_recogniser_heard_differently': [(m[0], m[1]) for m in misses]}
json.dump(rep, open(f'{outdir}/narration_report.json', 'w'), indent=1); print(json.dumps(rep, indent=1))
sec = None
for L in lines:
    if L['sec'] != sec: sec = L['sec']; print(f"[{sec}] starts {L['start']:.2f}")
