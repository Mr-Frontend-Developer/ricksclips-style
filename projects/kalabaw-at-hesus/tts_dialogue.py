# One ElevenLabs dialogue take (eleven_v3 text-to-dialogue) for the two-voice script.  Run from the kit root:
#   python3 projects/kalabaw-at-hesus/tts_dialogue.py            -> prints the cost and stops
#   python3 projects/kalabaw-at-hesus/tts_dialogue.py --yes      -> spends the credits (ONE take)
import json, os, sys, urllib.request, urllib.error
here = os.path.dirname(os.path.abspath(__file__))
VOICES = {'HESUS': 'nPczCjzI2devNBz1zQrb', 'KALABAW': 'N2lVS1w4EtoT3dr4eOWO'}   # Brian, Callum
lines = [l.strip().split(':', 1) for l in open(os.path.join(here, 'script.txt')) if l.strip()]
inputs = [{'text': t.strip(), 'voice_id': VOICES[sp.strip()]} for sp, t in lines]
n = sum(len(i['text']) for i in inputs); print(f'{len(inputs)} lines, {n} characters -> about {n} credits (eleven_v3 dialogue), 1 take')
if '--yes' not in sys.argv: sys.exit('Not generated. Re-run with --yes once the cost is approved.')
key = [l.split('=', 1)[1].strip() for l in open('.env') if l.startswith('ELEVEN_API_KEY=')][0]
req = urllib.request.Request('https://api.elevenlabs.io/v1/text-to-dialogue?output_format=mp3_44100_128', method='POST',
      data=json.dumps({'inputs': inputs, 'model_id': 'eleven_v3'}).encode(), headers={'xi-api-key': key, 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'})
try:
    audio = urllib.request.urlopen(req, timeout=300).read()
except urllib.error.HTTPError as e:
    sys.exit(f'FAILED {e.code}: {e.read().decode()[:400]}')
out = os.path.join(here, 'Raw', 'dialogue.mp3'); open(out, 'wb').write(audio); print('wrote', out, len(audio) // 1024, 'KB')
json.dump([{'speaker': sp.strip(), 'text': t.strip()} for sp, t in lines], open(os.path.join(here, 'Raw', 'dialogue_lines.json'), 'w'), indent=1, ensure_ascii=False)
