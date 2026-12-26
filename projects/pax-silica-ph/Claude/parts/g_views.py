# Check-stills mode: blender -b -P scene.py -- --demo --views site --data data --out stills [--scale 0.5]
VIEWS = {
  'site': [
    ('site', (-2.0, 1.9, 13.0), (-3.0, 3.0, -6.0), 60, 0),                         # wide from the road: hut, billboard, site
    ('site', (-20.0, 2.2, 6.0), (-26.0, 0.8, -12.0), 54, -1),                   # paddies, carabao, egrets
    ('site', (12.0, 6.0, 8.0), (10.0, 1.0, -14.0), 60, 1, {'future': 1.0}),     # the planned park risen
    ('site', (20.0, 2.0, 2.0), (36.0, 4.0, -50.0), 46, 0, {'look': 'dusk'}),     # toward the old air base at dusk
  ],
  'room': [
    ('room', (90 - 2.2 + 2.6, 2.0, 2.8), (90 - 2.2, 0.9, -1.2), 54, 0),          # club table with country cards and the chip
    ('room', (90 + 1.2, 1.6, 3.6), (90 + 3.4, 1.1, 0.8), 50, 1),                 # senate podium
    ('room', (90 - 3.6, 1.5, 3.6), (90 - 4.3, 0.8, 2.2), 44, 0),                 # the DRAFT on the desk
  ],
}
if '--views' in argv and '--midshots' not in argv:
    want = arg('--views', 'site').split(','); FRAMES = []
    for name in want:
        for v in VIEWS[name]:
            sname, p, l, fov, roll = v[:5]; extra = v[5] if len(v) > 5 else {}
            FRAMES.append({'f': len(FRAMES), 'sid': sname, 'set': sname, 'actors': [], 'dof': {'focus': 10, 'cinf': 0}, 'cam': {'pos': list(p), 'look': list(l), 'fov': fov, 'roll': roll}, **extra})
    FR = [fr['f'] for fr in FRAMES]
_apply_kit = apply
def apply(f, st):
    used = _apply_kit(f, st); look_and_state(f, st); return used
