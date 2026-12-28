# An empty Blender scene, ready for baking or a test picture.
import bpy
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; w=bpy.data.worlds.new('w'); s.world=w; return s
