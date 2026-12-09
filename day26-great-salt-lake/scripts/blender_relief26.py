# Blender shaded relief for Day 26 (Bonneville basin). Ray-traced (Cycles), top-down orthographic camera.
# Usage: python3 blender_relief26.py <dem_png16> <max_elev_m> <exaggeration> <out_png> <width_px> <samples> <sun_alt_deg> <grid_x>
# The DEM covers 480 x 600 km (UTM 12N, 120 m cells), so 1 Blender unit = 240 km across a plane 2 units wide.
import sys, math, bpy, mathutils

dem_png, max_elev, exag, out_png, width_px, samples = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
alt_deg = float(sys.argv[7]); GX = int(sys.argv[8])
W_KM, H_KM = 480.0, 600.0
PLANE_W = 2.0; PLANE_H = PLANE_W * H_KM / W_KM
KM_PER_UNIT = W_KM / PLANE_W

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
bpy.ops.mesh.primitive_grid_add(x_subdivisions=GX, y_subdivisions=int(GX * H_KM / W_KM), size=1, calc_uvs=True)
terrain = bpy.context.active_object
terrain.scale = (PLANE_W, PLANE_H, 1)
bpy.ops.object.transform_apply(scale=True)
img = bpy.data.images.load(dem_png); img.colorspace_settings.name = 'Non-Color'
tex = bpy.data.textures.new('dem', type='IMAGE'); tex.image = img; tex.extension = 'EXTEND'
mod = terrain.modifiers.new('displace', 'DISPLACE')
mod.texture = tex; mod.texture_coords = 'UV'; mod.mid_level = 0.0
mod.strength = (max_elev / 1000.0) / KM_PER_UNIT * exag
bpy.ops.object.shade_smooth()
mat = bpy.data.materials.new('clay'); mat.use_nodes = True
bsdf = mat.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (0.8, 0.8, 0.8, 1); bsdf.inputs['Roughness'].default_value = 1.0
terrain.data.materials.append(mat)

cam_data = bpy.data.cameras.new('cam'); cam_data.type = 'ORTHO'; cam_data.ortho_scale = PLANE_H
cam = bpy.data.objects.new('cam', cam_data); scn.collection.objects.link(cam)
cam.location = (0, 0, 2.0); scn.camera = cam

sun_data = bpy.data.lights.new('sun', type='SUN'); sun_data.energy = 1.3; sun_data.angle = math.radians(3)
sun = bpy.data.objects.new('sun', sun_data); scn.collection.objects.link(sun)
alt, az = math.radians(alt_deg), math.radians(315)
d = mathutils.Vector((math.sin(az), math.cos(az), math.tan(alt))).normalized()
sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()

world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.28
world.node_tree.nodes['Background'].inputs['Color'].default_value = (1, 1, 1, 1)

scn.render.engine = 'CYCLES'
scn.cycles.device = 'CPU'; scn.cycles.samples = samples; scn.cycles.use_denoising = True; scn.cycles.max_bounces = 2
scn.render.resolution_x = width_px; scn.render.resolution_y = int(round(width_px * H_KM / W_KM)); scn.render.resolution_percentage = 100
scn.view_settings.view_transform = 'Standard'
scn.render.image_settings.file_format = 'PNG'; scn.render.image_settings.color_mode = 'BW'; scn.render.image_settings.color_depth = '16'
# render in horizontal strips to keep memory low; no denoiser so strips join without seams
NS = int(sys.argv[9]) if len(sys.argv) > 9 else 4
scn.cycles.use_denoising = False
scn.render.use_border = True; scn.render.use_crop_to_border = True
for k in range(NS):
    scn.render.border_min_x, scn.render.border_max_x = 0.0, 1.0
    scn.render.border_min_y, scn.render.border_max_y = 1 - (k + 1) / NS, 1 - k / NS
    scn.render.filepath = out_png.replace('.png', '_s%d.png' % k)
    bpy.ops.render.render(write_still=True)
    print('strip', k, 'done', flush=True)
print('rendered', out_png, 'strength', mod.strength)
