"""Titles, captions with speaker names and the end card for one part of 3:07, as one subtitle file (burnt in by ffmpeg).
Safe zone: nothing important above y=290, below y=1400, or right of x=890 between y=880 and 1400. Captions centred near y=1330, max 700 px wide.
usage: python3 make_ass.py ep1/timing.json ep1/overlay.ass <part number> "<hook line 1|line 2|line 3>" """
import sys, json
T = json.load(open(sys.argv[1])); out = sys.argv[2]; part = int(sys.argv[3]); hook = sys.argv[4].split('|')
E = T['events']; D = T['dur']
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return '%d:%02d:%05.2f' % (h, m, s)
head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hook,Anton,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,3,8,110,110,0,1
Style: Tag,Anton,50,&H0000D7FF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,4,0,1,5,2,8,110,110,0,1
Style: Cap,Anton,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,3,8,190,190,0,1
Style: Who,Anton,46,&H0000D7FF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,3,0,1,4,2,8,190,190,0,1
Style: Big,Anton,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,8,3,8,110,110,0,1
Style: Mid,Anton,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,6,3,8,110,110,0,1
Style: Small,Anton,40,&H00E6E6E6,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,4,2,8,110,110,0,1
Style: Shape,Anton,20,&H0000D7FF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
def add(a, b, style, text, layer=1): ev.append('Dialogue: %d,%s,%s,%s,,0,0,0,,%s' % (layer, ts(a), ts(b), style, text))
# hook, on screen from the first frame
hook_end = next((l['t1'] for l in T['lines'] if l['id'] == 'a1'), next(l for l in T['lines'] if l['id'] == 'n1')['t0'] - 0.35)
add(0, hook_end, 'Tag', r'{\pos(540,372)\fad(0,250)}3:07   ·   PART %d' % part)
for i, h in enumerate(hook):
    col = r'\c&H0000D7FF&' if i == len(hook) - 1 else ''
    add(0, hook_end, 'Hook', r'{\pos(540,%d)\fad(0,250)%s}%s' % (450 + i * 108, col, h))
# captions: short groups of words, timed inside each spoken line
NAMES = {'NORA': 'NORA', 'VOICE': 'CALLER' if part == 1 else 'THE CALLER  ·  3:07', 'ADAM': 'ADAM  ·  ON THE PHONE', 'OPERATOR': '911 OPERATOR', 'MAN': 'THE MAN  ·  BEHIND THE DOOR', 'END': '', 'NARR': ''}
for l in T['lines']:
    if l['who'] == 'END': continue
    words = l['text'].split(); groups = []; cur = []
    for w in words:
        cur.append(w)
        if len(' '.join(cur)) >= 15 or w[-1] in '.?!,': groups.append(' '.join(cur)); cur = []
    if cur: groups.append(' '.join(cur))
    merged = []
    for g in groups:
        if merged and len(merged[-1]) + len(g) < 13: merged[-1] += ' ' + g
        else: merged.append(g)
    tot = sum(len(g) + 2 for g in merged); t = l['t0']; dur = l['t1'] - l['t0']
    for i, g in enumerate(merged):
        d = dur * (len(g) + 2) / tot; a, b = t, t + d + (0.25 if i == len(merged) - 1 else 0); t += d
        col = r'\c&H00B4FFB4&' if l['who'] == 'VOICE' else (r'\c&H00FFFFFF&' if l['who'] == 'NORA' else r'\c&H00D7F0FF&')
        if not (part == 1 and l['id'] == 'n6'): add(a, b, 'Who', r'{\pos(540,1246)}%s' % NAMES[l['who']])  # close-up: the label would hide her mouth
        add(a, b, 'Cap', r'{\pos(540,1306)%s\fscx92\fscy92\t(0,90,\fscx100\fscy100)}%s' % (col, g.upper()))
# end card: darker picture, part tag, follow block with an arrow that clicks
e0 = E['end']
add(e0, D, 'Shape', r'{\pos(0,0)\1c&H000000&\1a&H78&\fad(350,0)\p1}m 0 0 l 1080 0 1080 1920 0 1920{\p0}', layer=0)
add(e0, D, 'Mid', r'{\pos(540,470)\fad(300,0)\c&H0000D7FF&}TO BE CONTINUED')
add(e0, D, 'Big', r'{\pos(540,560)\fad(300,0)}PART %d' % (part + 1))
bx, by, bw, bh = 540, 900, 520, 120
pill = 'm %d %d b %d %d %d %d %d %d l %d %d b %d %d %d %d %d %d' % (bx - bw // 2 + 60, by - 60, bx - bw // 2 - 20, by - 60, bx - bw // 2 - 20, by + 60, bx - bw // 2 + 60, by + 60, bx + bw // 2 - 60, by + 60, bx + bw // 2 + 20, by + 60, bx + bw // 2 + 20, by - 60, bx + bw // 2 - 60, by - 60)
tc = e0 + 1.25    # the click
add(e0 + 0.25, D, 'Shape', r'{\pos(0,0)\fad(250,0)\1c&H0000D7FF&\t(%d,%d,\1c&HFFFFFF&)\t(%d,%d,\1c&H0000D7FF&)\p1}%s{\p0}' % (int((tc - e0 - 0.25) * 1000), int((tc - e0 - 0.25) * 1000) + 90, int((tc - e0 - 0.25) * 1000) + 120, int((tc - e0 - 0.25) * 1000) + 320, pill), layer=1)
add(e0 + 0.25, D, 'Mid', r'{\pos(540,863)\fad(250,0)\c&H00000000&\bord0\shad0\fs70}FOLLOW  @onceyouwonder', layer=2)
arrow = 'm 0 0 l 0 62 16 48 28 76 40 70 28 44 48 44'
add(e0 + 0.45, D, 'Shape', r'{\move(900,1230,740,935,0,%d)\1c&HFFFFFF&\3c&H000000&\bord4\fscx170\fscy170\t(%d,%d,\fscx140\fscy140)\t(%d,%d,\fscx170\fscy170)\p1}%s{\p0}' % (int((tc - e0 - 0.5) * 1000), int((tc - e0 - 0.45) * 1000), int((tc - e0 - 0.45) * 1000) + 90, int((tc - e0 - 0.45) * 1000) + 120, int((tc - e0 - 0.45) * 1000) + 300, arrow), layer=3)
add(e0 + 0.5, D, 'Mid', r'{\pos(540,1010)\fad(250,0)}FOR PART %d' % (part + 1))
add(e0 + 0.7, D, 'Small', r'{\pos(540,1110)\fad(250,0)}Instagram  ·  YouTube  ·  Facebook')
open(out, 'w', encoding='utf-8').write(head + '\n'.join(ev) + '\n'); print('lines', len(ev))
