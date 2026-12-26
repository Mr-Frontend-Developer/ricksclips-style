PAX SILICA (PHILIPPINES) - render on the PC
====================================
1. Copy the whole project folder (with this Claude folder inside) to the PC, e.g.  <Shorts>\Projects\Pax Silica PH\Claude\
2. Needs on the PC: Blender (4.2 or newer), Python, ffmpeg (all on PATH).
3. Double-click RENDER.bat.
   - Renders 2,201 frames (0-2200) with EEVEE on the GPU. Safe to stop and re-run: it resumes.
   - Then adds the face glow (screen 0.4), burns in the captions (Lilita One) and the sound mix.
   - The finished video goes to ..\Rendered\pax_silica_ph.mp4 (a re-render becomes _v2, _v3; nothing is overwritten).
4. Before re-rendering after any change: delete the frames folder (resume skips existing frames).
Length: 73.38 s, 1080x1920, 30 fps. Mix: -14 LUFS, -2 dBTP.
