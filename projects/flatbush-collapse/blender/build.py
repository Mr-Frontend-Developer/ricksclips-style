# Joins the kit's Blender parts with this project's sets into scene.py:  python3 build.py
# Project parts that change frames/apply (g_views.py) go inside f_drive, after its demo block and before the render loop.
import os
here = os.path.dirname(os.path.abspath(__file__)); kit = os.path.join(here, '../../../blender/parts')
rd = lambda p: open(p, encoding='utf-8').read()
drive = rd(os.path.join(kit, 'f_drive.py')); cut = drive.index('\nimport time\n')
parts = [rd(os.path.join(kit, f)) for f in ('a_lib.py', 'b_props.py', 'c_fx.py')] + [rd(os.path.join(here, 'd_sets_flatbush.py')), rd(os.path.join(kit, 'e_cards_cam.py')),
         drive[:cut], rd(os.path.join(here, 'g_views.py')), drive[cut:]]
open(os.path.join(here, 'scene.py'), 'w', encoding='utf-8').write('\n'.join(parts))
print('built scene.py')
