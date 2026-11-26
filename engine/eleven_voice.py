"""Asks ElevenLabs to speak a script with the channel voice. The key and the voice id come from the environment (GitHub secrets), never from a file.
usage: python3 engine/eleven_voice.py voice/name.txt   ->  voice/name.mp3"""
import os, sys, json, urllib.request, urllib.error
src = sys.argv[1]; out = src.rsplit('.', 1)[0] + '.mp3'; text = open(src, encoding='utf-8').read().strip()
key = os.environ.get('ELEVENLABS_API_KEY', ''); voice = os.environ.get('ELEVENLABS_VOICE_ID', '')
if not key or not voice: sys.exit('Missing secret: ELEVENLABS_API_KEY or ELEVENLABS_VOICE_ID')
body = json.dumps({'text': text, 'model_id': os.environ.get('ELEVENLABS_MODEL', 'eleven_multilingual_v2')}).encode()
req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128', data=body, headers={'xi-api-key': key, 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
try:
    with urllib.request.urlopen(req, timeout=180) as r: data = r.read()
except urllib.error.HTTPError as e:
    sys.exit(f'ElevenLabs refused ({e.code}): ' + e.read().decode('utf-8', 'replace')[:600])
open(out, 'wb').write(data); print('characters sent:', len(text), '| saved', out, len(data), 'bytes')
