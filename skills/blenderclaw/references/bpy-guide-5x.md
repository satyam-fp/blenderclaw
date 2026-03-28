# Blender 5.x Python API Guide

Quick reference for writing bpy scripts that run in Blender 5.x headless mode.

## Script Template

Every object generation script should follow this pattern:

```python
import bpy
import os
import math

# 1. Clear the default scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# 2. Create your geometry
# ... (see recipes below)

# 3. Add materials
# ... (see materials section)

# 4. Save the .blend file
output_path = os.environ.get("BLEND_OUTPUT", "/tmp/output.blend")
os.makedirs(os.path.dirname(output_path), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=output_path)
print(f"Saved: {output_path}")
```

Run with:
```bash
BLEND_OUTPUT=/path/to/output.blend blender --background --python script.py
```

## Primitive Operations

### Create primitives

```python
# Cube
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))

# Plane
bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))

# Cylinder
bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=2, location=(0, 0, 1))

# Sphere (UV sphere)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0, 0, 2))

# Sphere (Ico sphere, better for low-poly)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.5, location=(0, 0, 2))

# Cone
bpy.ops.mesh.primitive_cone_add(radius1=1, depth=2, location=(0, 0, 1))

# Torus
bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.3, location=(0, 0, 1))
```

### Transform

```python
obj = bpy.context.active_object

# Position
obj.location = (2.0, 3.0, 0.0)

# Rotation (radians)
obj.rotation_euler = (0, 0, math.radians(45))

# Scale
obj.scale = (2.0, 1.0, 0.5)

# Rename
obj.name = "my_object"
```

### Referencing objects

```python
# Get active object (last created/selected)
obj = bpy.context.active_object

# Get object by name
obj = bpy.data.objects["my_object"]

# Select an object
obj.select_set(True)
bpy.context.view_layer.objects.active = obj

# Deselect all
bpy.ops.object.select_all(action='DESELECT')
```

## Mesh Editing (Edit Mode)

```python
import bmesh

obj = bpy.context.active_object
bpy.ops.object.mode_set(mode='EDIT')
bm = bmesh.from_edit_mesh(obj.data)

# Example: extrude top face of a cube
top_faces = [f for f in bm.faces if f.normal.z > 0.9]
bmesh.ops.extrude_face_region(bm, geom=top_faces)

bmesh.update_edit_mesh(obj.data)
bpy.ops.object.mode_set(mode='OBJECT')
```

## Materials (Principled BSDF)

Blender 5.x uses the Principled BSDF shader for PBR materials.

### Basic material

```python
mat = bpy.data.materials.new(name="my_material")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]

# Color (RGBA, values 0-1)
bsdf.inputs["Base Color"].default_value = (0.8, 0.2, 0.1, 1.0)

# Roughness (0=mirror, 1=matte)
bsdf.inputs["Roughness"].default_value = 0.7

# Metallic (0=dielectric, 1=metal)
bsdf.inputs["Metallic"].default_value = 0.0

# Assign to object
obj.data.materials.append(mat)
```

### Common material recipes

```python
# Stone: gray, very rough
stone = bpy.data.materials.new(name="stone")
stone.use_nodes = True
bsdf = stone.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.35, 0.33, 0.30, 1.0)
bsdf.inputs["Roughness"].default_value = 0.9

# Dark wood: brown, medium rough
wood = bpy.data.materials.new(name="dark_wood")
wood.use_nodes = True
bsdf = wood.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.25, 0.15, 0.08, 1.0)
bsdf.inputs["Roughness"].default_value = 0.6

# Metal: silver, smooth, metallic
metal = bpy.data.materials.new(name="metal")
metal.use_nodes = True
bsdf = metal.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.7, 0.7, 0.72, 1.0)
bsdf.inputs["Roughness"].default_value = 0.3
bsdf.inputs["Metallic"].default_value = 1.0

# Glass: transparent
glass = bpy.data.materials.new(name="glass")
glass.use_nodes = True
bsdf = glass.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.8, 0.9, 1.0, 1.0)
bsdf.inputs["Roughness"].default_value = 0.05
bsdf.inputs["Transmission Weight"].default_value = 0.9
```

## Parenting and Hierarchy

```python
# Set parent
child_obj.parent = parent_obj

# Clear parent
child_obj.parent = None
```

## Collections

```python
# Create a new collection
col = bpy.data.collections.new("MyCollection")
bpy.context.scene.collection.children.link(col)

# Move object to collection
col.objects.link(obj)
bpy.context.scene.collection.objects.unlink(obj)
```

## Modifiers

```python
# Subdivision surface
mod = obj.modifiers.new(name="Subsurf", type='SUBSURF')
mod.levels = 2
mod.render_levels = 2

# Bevel
mod = obj.modifiers.new(name="Bevel", type='BEVEL')
mod.width = 0.02
mod.segments = 2

# Solidify (add thickness to planes)
mod = obj.modifiers.new(name="Solidify", type='SOLIDIFY')
mod.thickness = 0.1

# Decimate (reduce poly count)
mod = obj.modifiers.new(name="Decimate", type='DECIMATE')
mod.ratio = 0.5

# Apply modifier
bpy.ops.object.modifier_apply(modifier=mod.name)
```

## Boolean Operations

```python
# Add boolean modifier
mod = obj.modifiers.new(name="Boolean", type='BOOLEAN')
mod.operation = 'DIFFERENCE'  # or 'UNION', 'INTERSECT'
mod.object = cutter_obj
bpy.ops.object.modifier_apply(modifier="Boolean")

# Delete the cutter after
bpy.data.objects.remove(cutter_obj, do_unlink=True)
```

## Lighting

```python
# Point light
bpy.ops.object.light_add(type='POINT', location=(2, 2, 3))
light = bpy.context.active_object.data
light.energy = 100
light.color = (1.0, 0.9, 0.7)

# Sun light
bpy.ops.object.light_add(type='SUN', location=(0, 0, 10))
sun = bpy.context.active_object.data
sun.energy = 3
sun.angle = math.radians(5)

# Area light
bpy.ops.object.light_add(type='AREA', location=(0, 0, 3))
area = bpy.context.active_object.data
area.energy = 200
area.size = 2

# Spot light
bpy.ops.object.light_add(type='SPOT', location=(0, 0, 4))
spot = bpy.context.active_object.data
spot.energy = 500
spot.spot_size = math.radians(45)
```

## Camera

```python
bpy.ops.object.camera_add(location=(7, -7, 5))
cam = bpy.context.active_object
cam.rotation_euler = (math.radians(60), 0, math.radians(45))

# Set as active camera
bpy.context.scene.camera = cam

# Focal length
cam.data.lens = 35
```

## Rendering (for script use)

```python
scene = bpy.context.scene

# Use Cycles for quality, EEVEE for speed
scene.render.engine = 'CYCLES'  # or 'BLENDER_EEVEE_NEXT'

# Resolution
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080

# Samples (lower = faster, noisier)
scene.cycles.samples = 64

# Output
scene.render.filepath = "/path/to/render.png"
scene.render.image_settings.file_format = 'PNG'

# Render
bpy.ops.render.render(write_still=True)
```

## Importing .blend Files

```python
# Append all objects from another .blend
filepath = "/path/to/other.blend"
with bpy.data.libraries.load(filepath) as (data_from, data_to):
    data_to.objects = data_from.objects
    data_to.materials = data_from.materials

# Link appended objects to scene
for obj in data_to.objects:
    if obj is not None:
        bpy.context.scene.collection.objects.link(obj)
```

## Common Pitfalls in Blender 5.x

- `bpy.ops.object.shade_smooth()` changed to `bpy.ops.object.shade_smooth_by_angle()`
- Always check `bpy.context.active_object` is not None before operating
- `read_factory_settings(use_empty=True)` gives a clean scene (no default cube/camera/light)
- File paths must be absolute when running in `--background` mode
- `os.makedirs` before `save_as_mainfile` to ensure the output directory exists
- Material node inputs may have different names across versions. Use `inputs.get()` with fallback.
