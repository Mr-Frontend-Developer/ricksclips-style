VIEWS = {'farm': [
    ('farm', (-24.0, 1.8, 6.0), (-26.0, 1.5, -10.0), 56, 0),          # paddies + tractor
    ('farm', (-21.0, 1.4, -1.0), (-23.0, 0.9, -5.0), 50, 0),          # plough + yoke by the dike
    ('farm', (-18.6, 1.4, 0.8), (-20.0, 0.9, -1.4), 46, 0),           # dairy table
    ('farm', (-8.6, 2.2, -1.6), (-9.6, 1.8, -4.0), 46, 0),            # rice bowl on the porch
    ('farm', (-16.0, 1.6, 6.0), (-22.0, 4.5, -12.0), 56, 0, {'look': 'sunrise', 'birds': 1}),   # sunrise + birds
]}
if '--views' in argv and '--midshots' not in argv:
    want = arg('--views', 'farm').split(','); FRAMES = []
    for name in want:
        for v in VIEWS[name]:
            sname, p, l, fov, roll = v[:5]; extra = v[5] if len(v) > 5 else {}
            FRAMES.append({'f': len(FRAMES), 'sid': sname, 'set': sname, 'actors': [], 'dof': {'focus': 8, 'cinf': 0}, 'cam': {'pos': list(p), 'look': list(l), 'fov': fov, 'roll': roll}, **extra})
    FR = [fr['f'] for fr in FRAMES]
_apply_kit = apply
def apply(f, st):
    used = _apply_kit(f, st); look_and_state(f, st); return used
