# Tagalog word timing for the dialogue: multilingual faster-whisper (base), aligned onto the script's exact words.
import json, re, difflib, os
from faster_whisper import WhisperModel
MODEL = os.path.expanduser('~/.cache/huggingface/hub/models--Systran--faster-whisper-base/snapshots/main')
lines = [l.strip().split(':', 1) for l in open('script.txt') if l.strip()]
script_words = []
for li, (sp, t) in enumerate(lines):
    for wd in re.sub(r'\[[^\]]*\]', '', t).split(): script_words.append((wd, sp.strip(), li))
m = WhisperModel(MODEL, compute_type='int8')
segs, info = m.transcribe('Raw/voice_tight.wav', language='tl', word_timestamps=True, initial_prompt=' '.join(w for w, _, _ in script_words))
heard = [{'w': x.word.strip(), 's': round(x.start, 3), 'e': round(x.end, 3)} for s in segs for x in s.words]
norm = lambda s: re.sub(r"[^a-z0-9']", '', s.lower())
A = [norm(w) for w, _, _ in script_words]; B = [norm(h['w']) for h in heard]
sm = difflib.SequenceMatcher(None, A, B, autojunk=False); times = [None] * len(A)
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op in ('equal', 'replace') and j2 > j1:
        for k in range(i2 - i1): jj = j1 + min(k, j2 - j1 - 1); times[i1 + k] = (heard[jj]['s'], heard[jj]['e'])
for i in range(len(times)):
    if times[i] is None:
        p = next((times[k] for k in range(i - 1, -1, -1) if times[k]), (0, 0)); n = next((times[k] for k in range(i + 1, len(times)) if times[k]), (p[1] + 0.3, p[1] + 0.6))
        times[i] = (p[1], max(p[1] + 0.12, min(n[0], p[1] + 0.35)))
out = [{'w': w, 's': t[0], 'e': t[1], 'speaker': sp, 'line': li} for (w, sp, li), t in zip(script_words, times)]
json.dump(out, open('work/words_fixed.json', 'w'), indent=1, ensure_ascii=False)
matched = sum(i2 - i1 for op, i1, i2, j1, j2 in sm.get_opcodes() if op == 'equal')
print(f'{len(A)} script words, {len(B)} heard, {matched} exact matches ({100*matched//len(A)}%)')
for li in range(len(lines)):
    ws = [o for o in out if o['line'] == li]; print(f"{ws[0]['s']:5.2f}-{ws[-1]['e']:5.2f}  {lines[li][0]:8s} {' '.join(o['w'] for o in ws)}")
