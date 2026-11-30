"""Talks to Metricool (the posting tool). Keys come from GitHub secrets, never from a file.
  python3 engine/metricool.py check                      -> shows which brand and networks the key can reach. Posts nothing.
  python3 engine/metricool.py post <public video url> <caption file> <title> <YYYY-MM-DDTHH:MM> [networks]
Sources: Metricool "Basic Guide for API Integration" (help.metricool.com)."""
import os, sys, json, urllib.request, urllib.error, urllib.parse
BASE = 'https://app.metricool.com/api'; TOKEN = os.environ.get('METRICOOL_TOKEN', ''); USER = os.environ.get('METRICOOL_USER_ID', ''); BLOG = os.environ.get('METRICOOL_BLOG_ID', '')
if not TOKEN or not USER: sys.exit('Missing secret: METRICOOL_TOKEN or METRICOOL_USER_ID')
def call(method, path, params, body=None):
    url = BASE + path + '?' + urllib.parse.urlencode(params); data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={'X-Mc-Auth': TOKEN, 'Content-Type': 'application/json', 'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=180) as r: return json.loads(r.read().decode() or 'null')
    except urllib.error.HTTPError as e: sys.exit(f'Metricool refused ({e.code}) on {path}: ' + e.read().decode('utf-8', 'replace')[:800])
mode = sys.argv[1]
if mode == 'check':
    brands = call('GET', '/admin/simpleProfiles', {'userId': USER}); print('brands this key can reach:', len(brands or []))
    for b in brands or []:
        nets = [k for k in ('instagram', 'facebook', 'tiktok', 'youtube', 'twitter', 'linkedin') if any(str(key).lower().startswith(k) and v for key, v in b.items())]
        print(' - brand:', b.get('label') or b.get('title') or '?', '| blogId matches secret:', str(b.get('id')) == str(BLOG), '| networks seen:', ', '.join(nets) or 'none found in the answer')
elif mode == 'post':
    if not BLOG: sys.exit('Missing secret: METRICOOL_BLOG_ID')
    url, capfile, title, when = sys.argv[2:6]; nets = (sys.argv[6] if len(sys.argv) > 6 else 'instagram,tiktok,youtube,facebook').split(',')
    body = {'publicationDate': {'dateTime': when + ':00', 'timezone': os.environ.get('POST_TIMEZONE', 'Europe/Paris')}, 'text': open(capfile, encoding='utf-8').read().strip(), 'providers': [{'network': n} for n in nets],
            'media': [url], 'saveExternalMediaFiles': True, 'autoPublish': True}
    if 'instagram' in nets: body['instagramData'] = {'type': 'REEL'}
    if 'facebook' in nets: body['facebookData'] = {'type': 'REEL'}
    if 'youtube' in nets: body['youtubeData'] = {'type': 'short', 'title': title[:95]}
    if 'tiktok' in nets: body['tiktokData'] = {'privacyOption': 'PUBLIC_TO_EVERYONE'}
    res = call('POST', '/v2/scheduler/posts', {'blogId': BLOG, 'userId': USER}, body); d = (res or {}).get('data', res) or {}
    print('scheduled for', when, 'on', ', '.join(nets), '| post id:', d.get('id'), '| media kept:', bool(d.get('media')))
else: sys.exit('use: check | post')
