"""Turns a story (story.json, written by the brain) into the narration script and the data file the film page reads.
usage: build_script.py <story.json> <script.json> <story.js>"""
import sys, json, re
story_p, script_p, storyjs_p = sys.argv[1:4]
ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
ORD = {'one': 'first', 'two': 'second', 'three': 'third', 'five': 'fifth', 'eight': 'eighth', 'nine': 'ninth', 'twelve': 'twelfth'}


def below100(n):
    if n < 20: return ONES[n]
    return TENS[n // 10] + ('-' + ONES[n % 10] if n % 10 else '')


def words(n):
    if n < 100: return below100(n)
    if n < 1000: return ONES[n // 100] + ' hundred' + (' and ' + below100(n % 100) if n % 100 else '')
    for size, name in ((10 ** 12, 'trillion'), (10 ** 9, 'billion'), (10 ** 6, 'million'), (1000, 'thousand')):
        if n >= size:
            rest = n % size
            return words(n // size) + ' ' + name + ((' and ' if rest < 100 else ' ') + words(rest) if rest else '')


def year(n):
    if 2000 <= n <= 2009: return 'two thousand' + (' and ' + ONES[n % 100] if n % 100 else '')
    a, b = n // 100, n % 100
    return below100(a) + ' ' + ('hundred' if b == 0 else ('oh ' + ONES[b] if b < 10 else below100(b)))


def ordinal(n):
    w = words(n); head, sep, last = w.rpartition('-') if '-' in w.split()[-1] else w.rpartition(' ')
    if last in ORD: last = ORD[last]
    elif last.endswith('y'): last = last[:-1] + 'ieth'
    else: last += 'th'
    return head + sep + last


def say_token(tok):
    m = re.match(r"^([^\w@$]*)(.*?)([^\w%]*)$", tok); pre, core, post = m.groups()
    if core.lower() == '@onceyouwonder': return 'once you wonder' + post
    if not re.search(r'\d', core): return tok
    c = core.replace(',', '')
    m = re.fullmatch(r'(\d+)(st|nd|rd|th)', c)
    if m: return pre + ordinal(int(m.group(1))) + post
    m = re.fullmatch(r'(\d+)s', c)                                   # the 1990s
    if m and len(m.group(1)) == 4: return pre + year(int(m.group(1)))[:-1].rstrip('y') + ('ies' if year(int(m.group(1))).endswith('y') else 's') + post
    m = re.fullmatch(r'(\$?)(\d+)(?:\.(\d+))?(%?)([A-Za-z]*)', c)
    if m:
        d, a, frac, pct, unit = m.groups(); n = int(a)
        w = year(n) if (not frac and not d and not pct and len(a) == 4 and 1100 <= n <= 2099 and ',' not in core) else words(n)
        if frac: w += ' point ' + ' '.join(ONES[int(x)] for x in frac)
        if pct: w += ' percent'
        if d: w += ' dollars'
        if unit: w += ' ' + unit
        return pre + w + post
    out = []                                                           # mixed letters and digits, like CO2
    for part in re.findall(r'[A-Za-z]+|\d+', c):
        out.append(' '.join(part) if part.isupper() and len(part) <= 3 else (words(int(part)) if part.isdigit() else part))
    return pre + ' '.join(out) + post


def caps_for(text):
    ws = text.split(); n = len(text)
    k = 1 if n <= 30 else (2 if n <= 62 else 3)
    if k == 1 or len(ws) < k: return None
    lines, cur, target = [], [], n / k
    for i, w in enumerate(ws):
        cur.append(w)
        left_words = len(ws) - i - 1; left_lines = k - len(lines) - 1
        if left_lines > 0 and (len(' '.join(cur)) >= target - 3 or left_words == left_lines) and left_words >= left_lines:
            lines.append(' '.join(cur)); cur = []
    if cur: lines.append(' '.join(cur))
    return '/'.join(lines)


story = json.load(open(story_p)); P = []; n = 0
for si, sc in enumerate(story['scenes']):
    sc['ids'] = []
    lines = [re.sub(r'\s+', ' ', l).strip() for l in sc['lines'] if l.strip()]
    if si == len(story['scenes']) - 1: lines.append('Follow @onceyouwonder.')
    for li, text in enumerate(lines):
        pid = f'p{n}'; n += 1; toks = text.split(); says = [say_token(t) for t in toks]
        d = {'id': pid, 'sec': 'all', 'text': text, 'gap': 0.3 if li < len(lines) - 1 else 0.45}
        c = caps_for(text)
        if c: d['caps'] = c
        if says != toks: d['say'] = ' '.join(says); d['map'] = [len(s.split()) for s in says]
        P.append(d); sc['ids'].append(pid)
P[-1]['gap'] = 0.3
json.dump({'title': story.get('title', ''), 'series': 'WHAT IF?', 'version': 1, 'voice': 'am_michael', 'phrases': P}, open(script_p, 'w'), indent=1)
open(storyjs_p, 'w').write('window.STORY=' + json.dumps(story) + ';')
print(len(P), 'phrases,', sum(len(p.get('say', p['text']).split()) for p in P), 'spoken words')
for p in P:
    if 'say' in p: print('  say:', p['say'])
