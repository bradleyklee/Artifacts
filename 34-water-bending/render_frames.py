import bpy
from pathlib import Path
s=bpy.context.scene
s.cycles.samples=14;s.cycles.use_denoising=False
s.render.resolution_x=640;s.render.resolution_y=640
s.frame_start=19;s.frame_end=55;s.frame_step=2
s.render.filepath=str(Path.cwd()/'frames'/'frame_')
bpy.ops.render.render(animation=True)
