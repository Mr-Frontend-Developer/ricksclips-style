# Pre-delivery checklist: Flatbush collapse (RULEBOOK.md)

Deviations marked ⚠ were chosen with the user for a respectful real-tragedy video (no comedy formula).

- [x] ⚠ Story with a person, a trick and a twist, not an explainer — **deviation:** factual news story (user's choice of topic and "respectful, no jokes" tone); no money lane, no mockery, no jokes. Title options in DESCRIPTION.txt.
- [x] Hook: context ("survey… cracks… apartment building in Flatbush"), lean, snapback ("By November, the building was gone"); frame 0 already moving with the engineer and a crack; second beat (camera flash) at 2.3 s.
- [x] Every clause has a story action + camera move (TIMELINE.md, 32 shots).
- [x] Every shot ≥ 4 motion layers incl. A/D + F + G (actors acting on words, living street/dust/lights, foreground parallax). QA: 98.9 % frames moving.
- [x] New cast approved (12 characters, cast_sheet.jpg); faces pure white (locked renderer); 3+ characters in shots 5, 10, 19–22, 30.
- [x] Only characters are 2D; rubble, dust, candles, notice, signs are 3D. No feet/body-only frames in the mid-shot check.
- [x] ≥ 4 hue families; bright day / saturated blue night; in-world signs: FLATBUSH AV, permit board, COMING SOON poster, STOP WORK ORDER, 14 FT marker, DELI, folder label.
- [x] Mid-shot stills of all 32 shots checked over 4 rounds (contact_sheet_v1.jpg); 19 framing problems fixed.
- [x] `qa_motion.py` on a full-length low-res proxy → **PASS** (with and without captions): moving 98.9 %, dead 1.1 %, longest dead 0.53 s, moving area 30.4 % (narrow pass), composition change 1.49 s, hard cuts 1. Advisory: pull-back frames 10.8 % (LOW).
- [x] ⚠ Audio: one voice take (Brian, auditioned from samples), compressed 3:1, Moonlight ~20 dB under, -14.3 LUFS / -1.9 dBTP, no clipped words. **Deviation:** 34 SFX cues (~5 per 10 s, not 8) to keep the tone quiet.
- [x] ⚠ Ending — **deviation:** quiet callback to the hook (survey still on file, the gap outside), not a spectacle; the spectacle is the collapse at 35 s. Cut 0.3 s after the last word.
- [x] Output named so nothing is overwritten (RENDER.bat → ..\Rendered\flatbush_collapse.mp4, then _v2, _v3).

Rule 48: (a) full proxy passes ✓ (b) arm blends quantised to 0.02 ✓ (c) sets got detail passes; side-by-side with reference/celyxi not done formally — sets are simpler than the Celyxi bar ⚠ (d) voice auditioned ✓ (e) this list ✓.
Not verified by Claude: the sound mix by ear (no audio playback), the Moonlight licence on the artist's site, the final EEVEE look on the PC GPU.
