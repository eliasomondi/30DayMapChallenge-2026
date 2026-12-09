# Blender shaded relief for Day 23. Ray-traced (Cycles), top-down orthographic camera, low sun from the north-west.
# Usage: python3 blender_relief.py <dem_png16> <max_elev_m> <exaggeration> <out_png> <width_px> <samples>
import sys, math, bpy

dem_png, max_elev, exag, out_png, width_px, samples = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
GX = int(sys.argv[8]) if len(sys.argv) > 8 else 2400
W_DEG, H_DEG = 50.0, 25.0                      # map extent: 18.5W-31.5E, 11S-14N
PLANE_W = 2.0; PLANE_H = PLANE_W * H_DEG / W_DEG
KM_PER_UNIT = (W_DEG * 111.32) / PLANE_W       # near the equator, 1 degree ~ 111 km both ways

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

# terrain mesh: dense grid displaced by the DEM
bpy.ops.mesh.primitive_grid_add(x_subdivisions=GX, y_subdivisions=GX // 2, size=1, calc_uvs=True)
terrain = bpy.context.active_object
terrain.scale = (PLANE_W, PLANE_H, 1)
bpy.ops.object.transform_apply(scale=True)
img = bpy.data.images.load(dem_png)
img.colorspace_settings.name = 'Non-Color'
tex = bpy.data.textures.new('dem', type='IMAGE'); tex.image = img; tex.extension = 'EXTEND'
mod = terrain.modifiers.new('displace', 'DISPLACE')
mod.texture = tex; mod.texture_coords = 'UV'; mod.mid_level = 0.0
mod.strength = (max_elev / 1000.0) / KM_PER_UNIT * exag
bpy.ops.object.shade_smooth()

mat = bpy.data.materials.new('clay'); mat.use_nodes = True
bsdf = mat.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.8, 0.8, 0.8, 1); bsdf.inputs['Roughness'].default_value = 1.0
terrain.data.materials.append(mat)

# camera straight down, orthographic, framing the extent exactly
cam_data = bpy.data.cameras.new('cam'); cam_data.type = 'ORTHO'; cam_data.ortho_scale = PLANE_W
cam = bpy.data.objects.new('cam', cam_data); scn.collection.objects.link(cam)
cam.location = (0, 0, 1.0); cam.rotation_euler = (0, 0, 0); scn.camera = cam

# sun from the north-west, fairly low, with soft shadow edges
sun_data = bpy.data.lights.new('sun', type='SUN'); sun_data.energy = 1.3; sun_data.angle = math.radians(4)
sun = bpy.data.objects.new('sun', sun_data); scn.collection.objects.link(sun)
alt, az = math.radians(float(sys.argv[7]) if len(sys.argv) > 7 else 32), math.radians(315)
# a sun light shines along its local -Z, so aim local +Z at the sun
import mathutils
d = mathutils.Vector((math.sin(az), math.cos(az), math.tan(alt))).normalized()   # direction toward the sun (y = north)
sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()

# soft sky fill so shadowed slopes keep some detail
world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.25
world.node_tree.nodes['Background'].inputs['Color'].default_value = (1, 1, 1, 1)

scn.render.engine = 'CYCLES'
scn.cycles.device = 'CPU'; scn.cycles.samples = samples; scn.cycles.use_denoising = True
scn.cycles.max_bounces = 2
scn.render.resolution_x = width_px; scn.render.resolution_y = int(width_px * H_DEG / W_DEG); scn.render.resolution_percentage = 100
scn.view_settings.view_transform = 'Standard'
scn.render.image_settings.file_format = 'PNG'; scn.render.image_settings.color_mode = 'BW'; scn.render.image_settings.color_depth = '16'
scn.render.filepath = out_png
bpy.ops.render.render(write_still=True)
print('rendered', out_png, 'strength', mod.strength)
