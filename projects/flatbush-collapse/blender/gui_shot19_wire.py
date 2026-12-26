import bpy, math
from mathutils import Euler, Vector
OUT = r"/Users/kennsmac/Library/Mobile Documents/com~apple~CloudDocs/Downloads/ricksclips-style 2/projects/flatbush-collapse/Raw/blender_ui"
def setup():
    win = bpy.context.window_manager.windows[0]; scr = win.screen
    v3d = next(a for a in scr.areas if a.type == 'VIEW_3D'); sp = v3d.spaces.active; r3 = sp.region_3d
    sp.shading.type = 'WIREFRAME'; sp.shading.wireframe_color_type = 'SINGLE'; sp.overlay.show_overlays = True; sp.show_gizmo = True
    r3.view_perspective = 'PERSP'; r3.view_location = Vector((3.0, 6.0, 4.0)); r3.view_distance = 30.0
    r3.view_rotation = Euler((math.radians(68), 0, math.radians(32))).to_quaternion()
    for o in bpy.context.view_layer.objects: o.select_set(False)
    card = bpy.data.objects.get('hero')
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
bpy.app.timers.register(shoot('collapse_wireframe_overview.png'), first_interval=12.0)
bpy.app.timers.register(camview, first_interval=14.0)
bpy.app.timers.register(shoot('collapse_wireframe_camera.png'), first_interval=20.0)
def bye():
    bpy.ops.wm.quit_blender(); return None
bpy.app.timers.register(bye, first_interval=23.0)
