# Final mix: compressed dialogue + Discover (~20 dB under) + Mixkit SFX on story beats -> mix.wav (-14 LUFS, -2 dBTP).  python3 audio/mix.py
import subprocess, json, os
D = 55.96
def peak(p):
    out = subprocess.run(['ffmpeg', '-i', p, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float([l.split('max_volume:')[1].split()[0] for l in out.splitlines() if 'max_volume' in l][-1])
def dur_of(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
def lufs(p):
    out = subprocess.run(['ffmpeg', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    vals = [l.split()[1] for l in out.splitlines() if l.strip().startswith('I:')]
    try: return float(vals[-1])
    except: return -30.0
# cue: (file, start_in_video_s, source_offset_s, duration_s, level_dB_vs_voice, extra_filters)
#   beds ~ -22..-26 dB under the voice, hits ~ -12 dB, the collapse rumble -9 dB (low-passed, no bang)
C = [
 # beds: countryside air, tractor engine while it works, birds
 ('city_ambience', 0.0, 3.0, 55.96, -31, 'lowpass=f=700,afade=t=in:d=0.6,afade=t=out:st=54.9:d=1.0'),
 ('construction_bulldozer', 0.0, 20.0, 8.6, -24, 'lowpass=f=600,afade=t=in:d=0.3,afade=t=out:st=8.0:d=0.6'),
 ('construction_bulldozer', 15.0, 40.0, 4.0, -24, 'lowpass=f=600,afade=t=in:d=0.4,afade=t=out:st=3.4:d=0.6'),
 ('pigeon_coo', 4.6, 0.0, 4.0, -26, 'afade=t=in:d=0.3,afade=t=out:st=3.4:d=0.6'),
 ('pigeon_coo', 35.2, 0.0, 6.0, -23, 'afade=t=in:d=0.3,afade=t=out:st=5.4:d=0.6'),
 ('pigeon_coo', 51.0, 0.0, 4.9, -25, 'afade=t=in:d=0.4,afade=t=out:st=4.3:d=0.6'),
 # hits
 ('air_woosh', 6.75, 0, 1.0, -19, 'afade=t=out:st=0.7:d=0.3'),
 ('air_woosh', 11.62, 0, 1.0, -20, 'afade=t=out:st=0.7:d=0.3'),
 ('air_woosh', 26.72, 0, 1.0, -20, 'afade=t=out:st=0.7:d=0.3'),
 ('pigeons_flutter', 35.3, 0, 2.2, -15, 'afade=t=out:st=1.7:d=0.5'),
 ('pigeons_flutter', 38.9, 0, 2.2, -19, 'afade=t=out:st=1.7:d=0.5'),
 ('air_woosh', 42.42, 0, 1.0, -21, 'afade=t=out:st=0.7:d=0.3'),
 ('air_woosh', 52.4, 0, 1.4, -18, 'afade=t=out:st=1.1:d=0.3'),
 ('pigeons_flutter', 53.0, 0, 2.2, -19, 'afade=t=out:st=1.7:d=0.5'),
]
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(here, '..'))
LV = lufs('audio/voice_comp.wav'); LM = lufs('audio/music_cut.wav')
# beds (long files) are set by loudness; short hits by peak (loudness is unreliable on <3 s clips), relative to the voice's own peak
VP = peak('audio/voice_comp.wav')
names = sorted({c[0] for c in C}); is_bed = {n: dur_of(f'sfx/{n}.mp3') >= 3.5 for n in names}
ref = {n: (lufs(f'sfx/{n}.mp3') if is_bed[n] else peak(f'sfx/{n}.mp3')) for n in names}
ins = ['-i', 'audio/voice_comp.wav', '-i', 'audio/music_cut.wav']; fc = [f'[1:a]volume={(LV - 20) - LM:.2f}dB[m]']; labels = ['[0:a]', '[m]']
for k, (n, t, off, dur, lev, extra) in enumerate(C):
    ins += ['-i', f'sfx/{n}.mp3']; g = ((LV if is_bed[n] else VP) + lev) - ref[n]; g = max(-60.0, min(30.0, g)); idx = k + 2
    chain = f'[{idx}:a]atrim=start={off}:duration={dur},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo' + (',' + extra if extra else '') + f',volume={g:.2f}dB,adelay={int(t * 1000)}|{int(t * 1000)}[s{k}]'
    fc.append(chain); labels.append(f'[s{k}]')
fc.append(''.join(labels) + f'amix=inputs={len(labels)}:normalize=0:duration=first,atrim=duration={D},loudnorm=I=-14:TP=-2:LRA=9[out]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', '-ac', '2', 'audio/mix.wav'], check=True)
json.dump([dict(zip(['file', 'at', 'offset', 'dur', 'dB_vs_voice', 'fx'], c)) for c in C], open('audio/sfx_cues.json', 'w'), indent=1)
print('cues:', len(C), '| hits (non-bed):', sum(1 for c in C if c[3] < 5), '| wrote audio/mix.wav')
