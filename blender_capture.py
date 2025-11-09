# blender_capture.py
# Usage:
# blender --background --python blender_capture.py -- original.obj recon.obj output.png

import sys, os
argv = sys.argv
if "--" in argv:
    argv = argv[argv.index("--") + 1:]
else:
    argv = []

if len(argv) < 3:
    print("Usage: blender --background --python blender_capture.py -- original.obj recon.obj output.png")
    sys.exit(1)

orig_path = os.path.abspath(argv[0])
recon_path = os.path.abspath(argv[1])
out_path = os.path.abspath(argv[2])

import bpy
from mathutils import Vector

# helper: object import using Blender 4.x API (with fallback)
def import_obj_wm(path, obj_name):
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")
    try:
        # preferred in newer Blender
        bpy.ops.wm.obj_import(filepath=path)
    except Exception:
        # fallback to legacy importer if present
        try:
            bpy.ops.import_scene.obj(filepath=path)
        except Exception as e:
            raise RuntimeError(f"Both new and legacy OBJ import operators failed: {e}")
    imported = [o for o in bpy.context.selected_objects]
    if not imported:
        return None
    obj = imported[0]
    obj.name = obj_name
    return obj

# Clear default scene to start clean
bpy.ops.wm.read_factory_settings(use_empty=True)

# Import meshes
orig = import_obj_wm(orig_path, "ORIG")
recon = import_obj_wm(recon_path, "RECON")

if orig is None:
    raise RuntimeError(f"Failed to import original mesh: {orig_path}")
if recon is None:
    raise RuntimeError(f"Failed to import reconstructed mesh: {recon_path}")

# Ensure mesh objects list
objs = [o for o in (orig, recon) if o is not None and o.type == 'MESH']
if not objs:
    raise RuntimeError("No mesh objects found after import.")

# Set origins to geometry and move to world origin for consistent overlay
for o in objs:
    bpy.context.view_layer.objects.active = o
    try:
        bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    except Exception:
        # some imports produce non-standard objects; ignore if origin_set fails
        pass
    o.location = (0.0, 0.0, 0.0)

# Create simple material using nodes
def make_mat(name, color, alpha=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    # clear nodes
    for n in list(nodes):
        nodes.remove(n)
    out = nodes.new(type='ShaderNodeOutputMaterial')
    bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Roughness"].default_value = 0.6
    bsdf.inputs["Alpha"].default_value = alpha
    links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    if alpha < 1.0:
        mat.blend_method = 'BLEND'
    return mat

mat_orig = make_mat("Mat_Orig_Blue", (0.45, 0.6, 0.85), alpha=1.0)
mat_recon = make_mat("Mat_Recon_Orange", (0.95, 0.55, 0.2), alpha=0.45)

# Assign materials
if orig.data.materials:
    orig.data.materials[0] = mat_orig
else:
    orig.data.materials.append(mat_orig)

if recon.data.materials:
    recon.data.materials[0] = mat_recon
else:
    recon.data.materials.append(mat_recon)

# Scene and render settings
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.film_transparent = True

# Create camera and position it to frame objects
cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

# Compute bounding box for both objects combined
min_co = Vector((1e9, 1e9, 1e9))
max_co = Vector((-1e9, -1e9, -1e9))
for o in objs:
    # world-space bounding box
    for v in o.bound_box:
        vv = o.matrix_world @ Vector(v)
        min_co = Vector((min(min_co[i], vv[i]) for i in range(3)))
        max_co = Vector((max(max_co[i], vv[i]) for i in range(3)))
center = (min_co + max_co) / 2.0
size = (max_co - min_co).length
if size <= 0:
    size = 1.0

# Position camera relative to center so objects fit nicely
cam.location = (center.x + size * 1.3, center.y - size * 1.3, center.z + size * 0.9)
cam.rotation_euler = (1.05, 0.0, 0.9)
cam.data.lens = 35

# Add a simple area light
light_data = bpy.data.lights.new(name="KeyLight", type='AREA')
light_data.energy = 500
light = bpy.data.objects.new(name="KeyLight", object_data=light_data)
light.location = (center.x + size * 0.8, center.y - size * 0.8, center.z + size * 1.7)
scene.collection.objects.link(light)

# Optional: add a second fill light
fill_data = bpy.data.lights.new(name="FillLight", type='AREA')
fill_data.energy = 300
fill = bpy.data.objects.new(name="FillLight", object_data=fill_data)
fill.location = (center.x - size * 0.7, center.y + size * 0.7, center.z + size * 0.8)
scene.collection.objects.link(fill)

# Safely access the first view layer (robust across versions)
try:
    view_layer = scene.view_layers[0]
except Exception:
    # if no view layer exists, create default
    if hasattr(scene, "view_layers"):
        # try to get any existing by iterating
        layers = list(scene.view_layers)
        if layers:
            view_layer = layers[0]
        else:
            # nothing to do: continue without setting use_pass_combined
            view_layer = None
    else:
        view_layer = None

if view_layer is not None:
    try:
        view_layer.use_pass_combined = True
    except Exception:
        pass

# Render to file
# ensure output dir exists
out_dir = os.path.dirname(out_path)
if out_dir and not os.path.exists(out_dir):
    os.makedirs(out_dir, exist_ok=True)

scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = out_path

bpy.ops.render.render(write_still=True)
print("Saved render to:", out_path)
