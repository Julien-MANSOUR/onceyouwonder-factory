"""The brain: asks Claude to pick a subject, check it on the web and write the whole story for one short video.
usage: brain.py <out_story.json> [topic]
needs the environment variable ANTHROPIC_API_KEY. Uses only the Python standard library."""
import sys, os, json, re, time, datetime, urllib.request, urllib.error
OUT = sys.argv[1]; TOPIC = (sys.argv[2] if len(sys.argv) > 2 else '').strip()
KEY = os.environ['ANTHROPIC_API_KEY']; MODEL = os.environ.get('BRAIN_MODEL', 'claude-sonnet-5-5')
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
PRICE = {'in': 2.0, 'out': 10.0, 'search': 0.01}            # dollars per million tokens, and per search (Sonnet 5.5, Nov 2026)
usage = {'in': 0, 'out': 0, 'search': 0}


def call(messages, tools=None, max_tokens=6000):
    body = {'model': MODEL, 'max_tokens': max_tokens, 'system': SYSTEM, 'messages': messages}
    if tools: body['tools'] = tools
    req = urllib.request.Request('https://api.anthropic.com/v1/messages', data=json.dumps(body).encode(),
                                 headers={'x-api-key': KEY, 'anthropic-version': '2026-10-21', 'content-type': 'application/json'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=600) as r: res = json.load(r); break
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:500]
            if e.code in (429, 500, 502, 503, 529) and attempt < 3: time.sleep(20 * (attempt + 1)); continue
            raise SystemExit(f'Claude API error {e.code}: {msg}')
    u = res.get('usage', {}); usage['in'] += u.get('input_tokens', 0) + u.get('cache_read_input_tokens', 0) + u.get('cache_creation_input_tokens', 0)
    usage['out'] += u.get('output_tokens', 0); usage['search'] += (u.get('server_tool_use') or {}).get('web_search_requests', 0)
    return res


def ask(prompt, search=True):
    tools = [{'type': 'web_search_20250305', 'name': 'web_search', 'max_uses': 6}] if search else None
    messages = [{'role': 'user', 'content': prompt}]
    for _ in range(6):
        res = call(messages, tools)
        if res.get('stop_reason') == 'pause_turn': messages.append({'role': 'assistant', 'content': res['content']}); continue
        return ''.join(b.get('text', '') for b in res['content'] if b.get('type') == 'text')
    raise SystemExit('the model did not finish its turn')


SYSTEM = open(os.path.join(HERE, 'rules.md')).read()
hist_p = os.path.join(ROOT, 'stories', 'history.json')
history = json.load(open(hist_p)) if os.path.exists(hist_p) else []
today = datetime.date.today().isoformat()
subject = f'The subject is given: "{TOPIC}". Check it on the web first.' if TOPIC else \
    'Choose the subject yourself: search the web for a surprising, verified story from the last 7 days (space, the human body, the brain, animals, technology, video games, records, strange discoveries). It must make someone stop scrolling.'
KINDS = ['WHAT IF?', 'SUCCESS STORY', 'THIS WEEK']
# three different kinds every day: take the kind used longest ago (older entries without a kind count by position)
used = [h.get('series') for h in history if h.get('series') in KINDS]
kind = KINDS[len(history) % 3] if len(used) < 2 else min(KINDS, key=lambda k: max((i for i, u in enumerate(used) if u == k), default=-1))
KIND_HINT = {'WHAT IF?': 'a surprising, verified fact from science, space, the body, animals or technology. It does not need to be recent',
             'SUCCESS STORY': 'the biography of one successful person: how they started from nothing or failed first, and how they became successful. It does not need to be recent. Pick someone not used before',
             'THIS WEEK': f'one real piece of news from the last 7 days (today is {today}): a discovery, a space mission, new technology, a record, a surprising business or sports or culture story. It must be dated inside the last 7 days by your sources'}[kind]
if not TOPIC: subject = f'Kind of video today: "{kind}". Choose the subject yourself: search the web for {KIND_HINT}. It must make someone stop scrolling.'
prompt = f"""Today is {today}. {subject}
Subjects already used (do not repeat them): {json.dumps([h['title'] for h in history[-60:]])}
Write one story as JSON, exactly in the format of the rules, between <story> and </story>."""


ACTS = ['stand', 'walk', 'run', 'swim', 'dig', 'lift', 'type', 'point', 'look', 'jump', 'cheer', 'fall', 'sleep', 'think', 'float', 'climb', 'eat', 'push', 'dance', 'wave', 'hide', 'scared']
THINGS = ['float', 'swim', 'fly', 'fall', 'rise', 'bounce', 'spin', 'grow', 'shrink', 'shake', 'drive', 'chase', 'orbit', 'sink', 'zoom', 'walk']


def check(s):
    errs = []
    sc = s.get('scenes') or []
    if not 5 <= len(sc) <= 8: errs.append(f'need 5 to 8 scenes, got {len(sc)}')
    words = sum(len(l.split()) for x in sc for l in x.get('lines', []))
    if not 55 <= words <= 95: errs.append(f'spoken words must be 55 to 95, got {words}')
    for i, x in enumerate(sc):
        L = x.get('layout')
        if L not in ('hero', 'number', 'list', 'versus', 'talk', 'act'): errs.append(f'scene {i}: unknown layout {L}'); continue
        if not isinstance(x.get(L), dict): errs.append(f'scene {i}: missing "{L}" object')
        if not x.get('lines'): errs.append(f'scene {i}: no lines')
        for l in x.get('lines', []):
            if len(l) > 95: errs.append(f'scene {i}: line too long: {l[:40]}')
            if re.search(r'[#*_/\\<>=+]|\$', l): errs.append(f'scene {i}: forbidden symbol in spoken line: {l[:40]}')
        for t in x.get('title', []):
            if len(t) > 22: errs.append(f'scene {i}: title line over 22 characters: {t}')
        if L == 'number' and not isinstance((x.get('number') or {}).get('value'), (int, float)): errs.append(f'scene {i}: number.value must be a number')
        if L == 'versus':
            for k in 'ab':
                if not isinstance(((x.get('versus') or {}).get(k) or {}).get('value'), (int, float)): errs.append(f'scene {i}: versus.{k}.value must be a number')
        if L == 'act':
            c = x.get('act') or {}
            if not (c.get('char') or c.get('thing')): errs.append(f'scene {i}: act needs a "char" or a "thing"')
            for k in ('do', 'then'):
                if c.get(k) and c[k] not in ACTS: errs.append(f'scene {i}: act.{k} "{c[k]}" is not in the list of actions')
            for k in ('thingDo', 'thingThen'):
                if c.get(k) and c[k] not in THINGS: errs.append(f'scene {i}: act.{k} "{c[k]}" is not in the list of thing moves')
        if L == 'list' and not 2 <= len((x.get('list') or {}).get('items') or []) <= 4: errs.append(f'scene {i}: list needs 2 to 4 items')
    s['series'] = {'TRUE STORY': 'SUCCESS STORY', 'GOOD TO KNOW': 'WHAT IF?'}.get(s.get('series'), s.get('series'))
    if s.get('series') not in ('WHAT IF?', 'SUCCESS STORY', 'THIS WEEK'): s['series'] = 'WHAT IF?'
    if s['series'] == 'THIS WEEK': s['chip'] = 'THIS WEEK · ' + datetime.date.today().strftime('%b %-d').upper()
    if s['series'] != 'WHAT IF?' and sc and any(str(x).upper().startswith('WHAT IF') for x in (sc[0].get('title') or []) + (sc[0].get('lines') or [])[:1]): errs.append('only a "WHAT IF?" video may start with "What if". Start this kind as the rules say')
    if sc and not (sc[0].get('title') and sc[0].get('layout') in ('hero', 'act')): errs.append('scene 0 must be a hero or act scene with a title: it is the hook')
    if sum(1 for x in sc if x.get('layout') == 'act') < 3: errs.append('need at least 3 "act" scenes: people and things must move and do something')
    if not s.get('caption') or len(s['caption']) > 400: errs.append('caption missing or over 400 characters')
    if not 5 <= len(s.get('hashtags') or []) <= 12: errs.append('need 5 to 12 hashtags')
    if not s.get('sources'): errs.append('no sources')
    return errs


text = ask(prompt); story = None
for attempt in range(3):
    m = re.search(r'<story>(.*?)</story>', text, re.S); errs = ['no <story> block']
    if m:
        try: story = json.loads(m.group(1)); errs = check(story)
        except json.JSONDecodeError as e: errs = [f'JSON error: {e}']
    if not errs: break
    print('fixing:', errs, flush=True)
    text = ask('Here is your story:\n' + (m.group(1) if m else text)[:12000] + '\n\nIt has these problems:\n- ' + '\n- '.join(errs) +
               '\n\nSend the corrected full JSON between <story> and </story>. Keep the facts and sources.', search=False)
else:
    raise SystemExit('the story still has problems: ' + '; '.join(errs))
story['slug'] = today + '-' + re.sub(r'[^a-z0-9]+', '-', story.get('slug', story.get('title', 'video')).lower()).strip('-')[:40]
if '#onceyouwonder' not in [h.lower() for h in story['hashtags']]: story['hashtags'].insert(0, '#onceyouwonder')
cost = usage['in'] / 1e6 * PRICE['in'] + usage['out'] / 1e6 * PRICE['out'] + usage['search'] * PRICE['search']
story['made'] = {'date': today, 'model': MODEL, 'input_tokens': usage['in'], 'output_tokens': usage['out'], 'searches': usage['search'], 'estimated_cost_usd': round(cost, 3)}
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
json.dump(story, open(OUT, 'w'), indent=1, ensure_ascii=False)
print(f"story: {story['title']}  scenes: {len(story['scenes'])}  cost about ${cost:.3f}  ({usage})")
