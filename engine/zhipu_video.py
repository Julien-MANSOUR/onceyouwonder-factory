"""Asks Zhipu's CogVideoX-Flash (reported free) for short AI video clips, one per prompt, and saves them as mp4 files.
The key comes from the GitHub secret ZHIPU_API_KEY. Docs: docs.bigmodel.cn (video generation, asynchronous).
usage: python3 engine/zhipu_video.py clips/<name>/shots.json      shots.json = [{"id": "s1", "prompt": "...", "image_url": "(optional)"}]"""
import os, sys, json, time, urllib.request, urllib.error
KEY = os.environ.get('ZHIPU_API_KEY', '')
if not KEY: sys.exit('Missing secret: ZHIPU_API_KEY')
BASE = 'https://open.bigmodel.cn/api/paas/v4'; src = sys.argv[1]; folder = os.path.dirname(src); shots = json.load(open(src, encoding='utf-8'))
def call(method, path, body=None):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body else None, method=method, headers={'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r: return json.loads(r.read().decode())
    except urllib.error.HTTPError as e: sys.exit(f'Zhipu refused ({e.code}) on {path}: ' + e.read().decode('utf-8', 'replace')[:700])
jobs = []
for s in shots:
    body = {'model': os.environ.get('ZHIPU_MODEL', 'cogvideox-flash'), 'prompt': s['prompt'][:512], 'size': s.get('size', '1080x1920'), 'fps': 30, 'quality': 'quality', 'with_audio': False}
    if s.get('image_url'): body['image_url'] = s['image_url']
    r = call('POST', '/videos/generations', body); print('asked', s['id'], '->', r.get('id'), r.get('task_status')); jobs.append((s['id'], r.get('id'))); time.sleep(2)
left = dict(jobs); t0 = time.time(); ok = 0
while left and time.time() - t0 < 1500:
    time.sleep(15)
    for sid, jid in list(left.items()):
        r = call('GET', '/async-result/' + str(jid)); st = r.get('task_status')
        if st == 'SUCCESS':
            url = (r.get('video_result') or [{}])[0].get('url'); urllib.request.urlretrieve(url, os.path.join(folder, sid + '.mp4')); print('saved', sid, os.path.getsize(os.path.join(folder, sid + '.mp4')), 'bytes'); ok += 1; del left[sid]
        elif st == 'FAIL': print('FAILED', sid, json.dumps(r)[:300]); del left[sid]
print('clips made:', ok, 'of', len(shots)); sys.exit(0 if ok else 1)
