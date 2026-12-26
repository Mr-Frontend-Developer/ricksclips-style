# Final mix: compressed voice + Moonlight (~20 dB under) + Mixkit SFX on story beats -> mix.wav (-14 LUFS, -2 dBTP).  python3 audio/mix.py
import subprocess, json, os
D = 65.64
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
 ('city_ambience', 0.0, 2.0, 7.3, -24, 'afade=t=in:d=0.4,afade=t=out:st=6.9:d=0.4'),
 ('pigeon_coo', 0.2, 0.0, 4.0, -22, 'afade=t=out:st=3.4:d=0.6'),
 ('camera_shutter', 2.28, 0, 0.4, -12, ''),
 ('air_woosh', 2.40, 0, 1.0, -18, 'afade=t=out:st=0.7:d=0.3'),
 ('air_woosh', 4.35, 0, 1.0, -19, 'afade=t=out:st=0.7:d=0.3'),
 ('pigeons_flutter', 6.20, 0, 2.2, -14, 'afade=t=out:st=1.7:d=0.5'),
 ('city_ambience', 7.1, 20.0, 2.6, -27, 'lowpass=f=700,afade=t=in:d=0.3,afade=t=out:st=2.2:d=0.4'),
 ('ambulance_siren', 7.2, 1.0, 2.5, -27, 'lowpass=f=1800,afade=t=in:d=0.6,afade=t=out:st=1.9:d=0.6'),
 ('city_ambience', 9.6, 12.0, 16.0, -24, 'afade=t=in:d=0.4,afade=t=out:st=15.6:d=0.4'),
 ('air_woosh', 9.62, 0, 1.0, -17, 'afade=t=out:st=0.7:d=0.3'),
 ('air_woosh', 11.05, 0, 1.0, -18, 'afade=t=out:st=0.7:d=0.3'),
 ('construction_bulldozer', 11.0, 5.0, 5.55, -20, 'afade=t=in:d=0.4,afade=t=out:st=5.3:d=0.25'),
 ('air_woosh', 12.85, 0, 1.0, -19, 'afade=t=out:st=0.7:d=0.3'),
 ('paper_slide', 16.48, 0, 1.1, -11, ''),
 ('paper_slide', 21.58, 0, 1.1, -14, ''),
 ('paper_slide', 23.98, 0, 1.1, -15, ''),
 ('construction_bulldozer', 24.55, 30.0, 1.1, -20, 'afade=t=in:d=0.5,afade=t=out:st=0.8:d=0.3'),
 ('air_woosh', 24.10, 0, 1.0, -18, 'afade=t=out:st=0.7:d=0.3'),
 ('air_woosh', 25.70, 0, 1.2, -18, 'afade=t=out:st=0.9:d=0.3'),
 ('camera_shutter', 28.33, 0, 0.4, -12, ''),
 ('air_woosh', 31.95, 0, 1.0, -20, 'afade=t=out:st=0.7:d=0.3'),
 ('city_ambience', 31.9, 40.0, 3.6, -27, 'lowpass=f=900,afade=t=in:d=0.5,afade=t=out:st=3.2:d=0.4'),
 ('explosion_rocks_debris', 35.30, 0.0, 4.2, -9, 'lowpass=f=380,afade=t=in:d=0.25,afade=t=out:st=3.0:d=1.2'),
 ('falling_bricks', 36.85, 0, 3.0, -15, 'lowpass=f=2500'),
 ('falling_bricks', 41.05, 0, 3.0, -19, 'lowpass=f=3000'),
 ('falling_bricks', 42.05, 0.5, 2.5, -20, 'lowpass=f=3000'),
 ('ambulance_siren', 42.8, 0.0, 8.5, -26, 'lowpass=f=1800,afade=t=in:d=1.0,afade=t=out:st=7.3:d=1.2'),
 ('city_ambience', 37.7, 30.0, 23.0, -29, 'lowpass=f=700,afade=t=in:d=0.5,afade=t=out:st=22.4:d=0.6'),
 ('paper_slide', 54.25, 0, 1.1, -16, ''),
 ('air_woosh', 56.92, 0, 1.2, -18, 'afade=t=out:st=0.9:d=0.3'),
 ('city_ambience', 56.9, 50.0, 2.0, -25, 'afade=t=in:d=0.3,afade=t=out:st=1.6:d=0.4'),
 ('air_woosh', 58.95, 0, 1.0, -20, 'afade=t=out:st=0.7:d=0.3'),
 ('air_woosh', 61.85, 0, 1.2, -21, 'afade=t=out:st=0.9:d=0.3'),
 ('clock_ticking', 61.8, 3.0, 3.84, -18, 'afade=t=in:d=0.4,afade=t=out:st=3.3:d=0.5'),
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
