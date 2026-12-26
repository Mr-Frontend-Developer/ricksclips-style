# Check-stills mode: blender -b -P scene.py -- --demo --views street --data data --out stills [--scale 0.5]
# Each view = (set, cam pos, look-at, vertical fov, roll). three.js coords (y up, street toward +z).
VIEWS = {
  'street': [
    ('street', (1.5, 1.7, 13.0), (1.5, 5.0, -2.0), 58, 0),       # wide across Flatbush Ave: the building, deli, the lot fence
    ('street', (10.5, 2.4, 4.5), (3.6, 4.2, -6.5), 52, -1.5),    # angled: the north wall with the cracks, over the fence
    ('street', (8.4, 5.0, -1.0), (8.6, -3.0, -9.5), 58, 1.0),    # over the fence into the 14 ft pit
    ('street', (5.6, 3.2, -0.3), (3.5, 3.6, -3.4), 48, 0),       # macro on the cracks
  ],
  'interiors': [
    ('hall', (60.0 - 1.2, 1.5, 2.2), (60.6, 1.5, -3.4), 56, 0),          # hallway toward the front door
    ('hall', (60.0 + 0.9, 1.6, -1.6), (61.6, 1.7, -3.45), 46, 1.0),      # the cracks by the entrance
    ('records', (90.0 + 0.6, 1.5, 1.4), (90.5, 0.95, -0.2), 44, 0),       # macro: the survey folder in the open drawer
    ('records', (90.0 - 2.0, 1.7, 3.0), (90.6, 1.4, -0.8), 60, -1.0),     # pull back: the room, the window onto the night street
  ],
  'night': [
    ('street', (1.5, 1.7, 13.0), (1.5, 5.0, -2.0), 58, 0, {'look': 'dusk'}),                          # October dusk
    ('street', (2.0, 1.8, 14.0), (2.5, 4.4, -2.0), 60, 0, {'look': 'night'}),                         # November night, still standing
    ('street', (-0.5, 2.8, 12.0), (2.0, 2.4, -3.0), 62, -1.0, {'look': 'night', 'state': 'collapsed'}),  # after: rubble, truck, floodlights
    ('street', (7.0, 2.3, 3.2), (3.0, 1.6, -4.5), 52, 1.5, {'look': 'night', 'state': 'collapsed'}),   # rescue close: the mound
  ],
}
if '--views' in argv and '--midshots' not in argv:
    want = arg('--views', 'street').split(',')
    FRAMES = []
    for name in want:
        for v in VIEWS[name]:
            sname, p, l, fov, roll = v[:5]; extra = v[5] if len(v) > 5 else {}
            FRAMES.append({'f': len(FRAMES), 'sid': sname, 'set': sname, 'actors': [], 'dof': {'focus': 8, 'cinf': 0}, 'cam': {'pos': list(p), 'look': list(l), 'fov': fov, 'roll': roll}, **extra})
    FR = [fr['f'] for fr in FRAMES]

# per-frame lighting look + collapse state on top of the kit's apply()
_apply_kit = apply
def apply(f, st):
    used = _apply_kit(f, st); look_and_state(f, st); return used
