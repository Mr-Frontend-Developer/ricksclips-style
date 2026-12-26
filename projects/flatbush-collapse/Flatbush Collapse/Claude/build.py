# Joins parts/*.py into scene.py (project sets go after the kit parts; g_views sits inside f_drive, before the render loop).
import os
here = os.path.dirname(os.path.abspath(__file__)); P = lambda f: open(os.path.join(here, 'parts', f), encoding='utf-8').read()
drive = P('f_drive.py'); cut = drive.index('\nimport time\n')
open(os.path.join(here, 'scene.py'), 'w', encoding='utf-8').write('\n'.join([P('a_lib.py'), P('b_props.py'), P('c_fx.py'), P('d_sets_flatbush.py'), P('e_cards_cam.py'), drive[:cut], P('g_views.py'), drive[cut:]]))
print('built scene.py')
