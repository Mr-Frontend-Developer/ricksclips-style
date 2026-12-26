import bpy, math
from mathutils import Euler, Vector
OUT = r"/Users/kennsmac/Library/Mobile Documents/com~apple~CloudDocs/Downloads/ricksclips-style 2/projects/flatbush-collapse/Raw/blender_ui"
def setup():
    win = bpy.context.window_manager.windows[0]; scr = win.screen
    v3d = next(a for a in scr.areas if a.type == 'VIEW_3D'); sp = v3d.spaces.active; r3 = sp.region_3d
    sp.shading.type = 'SOLID'; sp.shading.color_type = 'SINGLE'; sp.shading.single_color = (0.8, 0.8, 0.8); sp.shading.light = 'STUDIO'; sp.shading.show_cavity = True; sp.shading.cavity_type = 'BOTH'; sp.overlay.show_overlays = True; sp.show_gizmo = True
    r3.view_perspective = 'PERSP'; r3.view_location = Vector((3.6, 0.6, 1.4)); r3.view_distance = 13.0
    r3.view_rotation = Euler((math.radians(62), 0, math.radians(38))).to_quaternion()
    for o in bpy.context.view_layer.objects: o.select_set(False)
    card = next((o for o in bpy.data.objects if o.name.startswith('card_worker1')), None) or bpy.data.objects.get('Shot21_Camera')
    if card: card.select_set(True); bpy.context.view_layer.objects.active = card
    return None
def shoot(name):
    def go():
        win = bpy.context.window_manager.windows[0]
        with bpy.context.temp_override(window=win, screen=win.screen, area=win.screen.areas[0]):
            bpy.ops.screen.screenshot(filepath=OUT + '/' + name)
        return None
    return go
def camview():
    win = bpy.context.window_manager.windows[0]
    v3d = next(a for a in win.screen.areas if a.type == 'VIEW_3D'); v3d.spaces.active.shading.type = 'WIREFRAME'; v3d.spaces.active.shading.wireframe_color_type = 'SINGLE'
    return None
bpy.app.timers.register(setup, first_interval=3.0)
bpy.app.timers.register(shoot('blender_ui_clay.png'), first_interval=12.0)
bpy.app.timers.register(camview, first_interval=14.0)
bpy.app.timers.register(shoot('blender_ui_wireframe.png'), first_interval=20.0)
def bye():
    bpy.ops.wm.quit_blender(); return None
bpy.app.timers.register(bye, first_interval=23.0)
