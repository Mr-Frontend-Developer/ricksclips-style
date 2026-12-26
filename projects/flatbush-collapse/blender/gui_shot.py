import bpy, math
from mathutils import Euler, Vector
OUT = r"/Users/kennsmac/Library/Mobile Documents/com~apple~CloudDocs/Downloads/ricksclips-style 2/projects/flatbush-collapse/Raw/blender_ui"
def setup():
    win = bpy.context.window_manager.windows[0]; scr = win.screen
    v3d = next(a for a in scr.areas if a.type == 'VIEW_3D'); sp = v3d.spaces.active; r3 = sp.region_3d
    sp.shading.type = 'MATERIAL'; sp.overlay.show_overlays = True; sp.show_gizmo = True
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
    v3d = next(a for a in win.screen.areas if a.type == 'VIEW_3D'); v3d.spaces.active.region_3d.view_perspective = 'CAMERA'
    return None
bpy.app.timers.register(setup, first_interval=3.0)
bpy.app.timers.register(shoot('blender_ui_scene.png'), first_interval=25.0)
bpy.app.timers.register(camview, first_interval=27.0)
bpy.app.timers.register(shoot('blender_ui_camera.png'), first_interval=45.0)
bpy.app.timers.register(lambda: bpy.ops.wm.quit_blender() or None, first_interval=48.0)
