# Pre-delivery checklist: Pax Silica in the Philippines (RULEBOOK.md)

- [x] ⚠ Story, not an explainer — **deviation:** current-affairs story (user's topic); balanced, lightly wry, no money lane, no mockery of real people. Title options in DESCRIPTION.txt.
- [x] Hook: context (official, America, "its own law", 4,000 acres), lean, snapback ("taken out of context"); frame 0 already moving.
- [x] Every clause has a story action + camera move (TIMELINE.md, 29 shots).
- [x] ≥ 4 motion layers per shot (acting on words, living set: carabao, egrets, laundry, jeepney, fan, LEDs; camera arcs for parallax).
- [x] New cast approved (10 characters); faces pure white; 3+ characters in shots 6, 14, 23, 28–29 (+ group ending).
- [x] Only characters are 2D; signs, chip, ore, factories, rice, stakes are 3D.
- [x] ≥ 4 hue families; bright day, dusk ending; in-world signs: FUTURE SITE billboard, 4,000 ACRES, PAX SILICA, country cards, SENATE HEARING, DRAFT, SARI-SARI STORE, CAPAS–CLARK.
- [x] Mid-shot stills of all 29 shots checked (3 rounds, 8 framing fixes) + full-proxy contact sheets for shot ends.
- [ ] ⚠ `qa_motion.py` on the full proxy: **avg moving area 29.3 % (target 30) — FAIL by 0.7.** All other targets pass (moving 99.5 %, dead 0.6 %, longest dead 0.2 s, composition change 1.29 s, hard cuts 1).
      **User decision (2026-12-01): "Ship it, verify after"** — render on the PC, then run qa_motion on the final mp4. The Workbench proxy renders many textured surfaces black/flat, so it under-counts motion; the final EEVEE render is expected to score higher.
- [x] Audio: one voice take (Brian), compressed, new music (Nield Grohm Hanging 1, logged in ../MUSIC_LOG.md) ~20 dB under, -14.1 LUFS / -2.0 dBTP, 32 SFX cues.
- [x] Ending: everyone arguing at the empty site (callback to "4,000 acres"), cut 0.3 s after the last word.
- [x] Output named so nothing is overwritten (..\Rendered\pax_silica_ph.mp4, then _v2…).

Open before upload: re-check that the framework agreement is still unsigned; keep the ElevenLabs attribution line.
After the PC render: copy Rendered\pax_silica_ph.mp4 back to projects/pax-silica-ph/Rendered/ on the Mac and run `python3 tools/study/qa_motion.py projects/pax-silica-ph/Rendered/pax_silica_ph.mp4`.
