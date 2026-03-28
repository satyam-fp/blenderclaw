# Procedural Generation Patterns

Common bpy recipes for generating objects procedurally.

## Walls

```python
def create_wall(name, width, height, thickness, location, rotation_z=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (width, thickness, height)
    obj.rotation_euler.z = rotation_z
    return obj
```

Four walls of a room:
```python
room_w, room_d, wall_h, wall_t = 10, 10, 3, 0.3
create_wall("wall_north", room_w, wall_h, wall_t, (0, room_d/2, wall_h/2))
create_wall("wall_south", room_w, wall_h, wall_t, (0, -room_d/2, wall_h/2))
create_wall("wall_east", room_d, wall_h, wall_t, (room_w/2, 0, wall_h/2), math.radians(90))
create_wall("wall_west", room_d, wall_h, wall_t, (-room_w/2, 0, wall_h/2), math.radians(90))
```

## Floor

```python
def create_floor(name, width, depth, location=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (width, depth, 1)
    return obj
```

## Table

```python
def create_table(name, width, depth, height, leg_radius=0.05, location=(0, 0, 0)):
    # Tabletop
    bpy.ops.mesh.primitive_cube_add(size=1, location=(location[0], location[1], location[2] + height))
    top = bpy.context.active_object
    top.name = f"{name}_top"
    top.scale = (width, depth, 0.05)

    # Legs
    leg_positions = [
        (width/2 - 0.1, depth/2 - 0.1),
        (-width/2 + 0.1, depth/2 - 0.1),
        (width/2 - 0.1, -depth/2 + 0.1),
        (-width/2 + 0.1, -depth/2 + 0.1),
    ]
    legs = []
    for i, (lx, ly) in enumerate(leg_positions):
        bpy.ops.mesh.primitive_cylinder_add(
            radius=leg_radius,
            depth=height,
            location=(location[0] + lx, location[1] + ly, location[2] + height/2)
        )
        leg = bpy.context.active_object
        leg.name = f"{name}_leg_{i}"
        legs.append(leg)

    return top, legs
```

## Chair

```python
def create_chair(name, location=(0, 0, 0), seat_height=0.45):
    parts = []
    x, y, z = location

    # Seat
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + seat_height))
    seat = bpy.context.active_object
    seat.name = f"{name}_seat"
    seat.scale = (0.4, 0.4, 0.03)
    parts.append(seat)

    # Back
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y + 0.18, z + seat_height + 0.4))
    back = bpy.context.active_object
    back.name = f"{name}_back"
    back.scale = (0.4, 0.03, 0.4)
    parts.append(back)

    # 4 Legs
    for i, (lx, ly) in enumerate([(0.15, 0.15), (-0.15, 0.15), (0.15, -0.15), (-0.15, -0.15)]):
        bpy.ops.mesh.primitive_cylinder_add(
            radius=0.02, depth=seat_height,
            location=(x + lx, y + ly, z + seat_height/2)
        )
        leg = bpy.context.active_object
        leg.name = f"{name}_leg_{i}"
        parts.append(leg)

    return parts
```

## Barrel / Cylinder Object

```python
def create_barrel(name, radius=0.3, height=0.8, location=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12,  # Low-poly
        radius=radius,
        depth=height,
        location=(location[0], location[1], location[2] + height/2)
    )
    obj = bpy.context.active_object
    obj.name = name
    return obj
```

## Arch / Doorway

```python
def create_arch(name, width=1.5, height=2.5, depth=0.3, location=(0, 0, 0)):
    # Create the wall block
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    wall = bpy.context.active_object
    wall.name = name
    wall.scale = (width, depth, height)
    wall.location.z = height / 2

    # Create cutter for the arch opening
    bpy.ops.mesh.primitive_cylinder_add(
        radius=width * 0.35, depth=depth + 0.1,
        location=(location[0], location[1], height * 0.6)
    )
    cutter = bpy.context.active_object
    cutter.rotation_euler.x = math.radians(90)

    # Boolean difference
    mod = wall.modifiers.new(name="Arch", type='BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    bpy.context.view_layer.objects.active = wall
    bpy.ops.object.modifier_apply(modifier="Arch")
    bpy.data.objects.remove(cutter, do_unlink=True)

    return wall
```

## Stairs

```python
def create_stairs(name, steps=8, step_width=1.5, step_depth=0.3, step_height=0.2, location=(0, 0, 0)):
    parts = []
    for i in range(steps):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(
            location[0],
            location[1] + i * step_depth,
            location[2] + (i + 0.5) * step_height
        ))
        step = bpy.context.active_object
        step.name = f"{name}_step_{i}"
        step.scale = (step_width, step_depth, step_height)
        parts.append(step)
    return parts
```

## Window Opening

```python
def create_window_opening(wall_obj, window_center_z=1.5, window_width=0.8, window_height=1.2):
    # Create cutter cube
    bpy.ops.mesh.primitive_cube_add(size=1, location=(
        wall_obj.location.x,
        wall_obj.location.y,
        window_center_z
    ))
    cutter = bpy.context.active_object
    cutter.scale = (window_width, wall_obj.scale.y + 0.1, window_height)

    # Boolean cut
    mod = wall_obj.modifiers.new(name="Window", type='BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cutter
    bpy.context.view_layer.objects.active = wall_obj
    bpy.ops.object.modifier_apply(modifier="Window")
    bpy.data.objects.remove(cutter, do_unlink=True)
```

## Low-Poly Tree

```python
def create_lowpoly_tree(name, trunk_height=1.5, crown_radius=1.2, location=(0, 0, 0)):
    x, y, z = location

    # Trunk (cylinder)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=6, radius=0.15, depth=trunk_height,
        location=(x, y, z + trunk_height/2)
    )
    trunk = bpy.context.active_object
    trunk.name = f"{name}_trunk"

    # Crown (ico sphere, low subdiv for low-poly look)
    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=1, radius=crown_radius,
        location=(x, y, z + trunk_height + crown_radius * 0.6)
    )
    crown = bpy.context.active_object
    crown.name = f"{name}_crown"

    return trunk, crown
```

## Bookshelf

```python
def create_bookshelf(name, width=1.0, height=2.0, depth=0.3, shelves=4, location=(0, 0, 0)):
    parts = []
    x, y, z = location
    shelf_t = 0.03
    side_t = 0.03

    # Back panel
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y + depth/2, z + height/2))
    back = bpy.context.active_object
    back.name = f"{name}_back"
    back.scale = (width, 0.01, height)
    parts.append(back)

    # Sides
    for side_x, suffix in [(width/2 - side_t/2, "right"), (-width/2 + side_t/2, "left")]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x + side_x, y, z + height/2))
        side = bpy.context.active_object
        side.name = f"{name}_{suffix}"
        side.scale = (side_t, depth, height)
        parts.append(side)

    # Shelves
    for i in range(shelves + 1):
        shelf_z = z + (height / shelves) * i
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, shelf_z))
        shelf = bpy.context.active_object
        shelf.name = f"{name}_shelf_{i}"
        shelf.scale = (width, depth, shelf_t)
        parts.append(shelf)

    return parts
```

## Tips

- For low-poly aesthetics, use `ico_sphere_add(subdivisions=1)` instead of UV spheres
- Use `vertices=6` or `vertices=8` on cylinders for a faceted low-poly look
- Apply materials per-face for multi-material objects using `obj.data.polygons[i].material_index`
- Use `shade_smooth_by_angle()` for a cleaner look on curved surfaces
- Keep geometry simple. A "detailed" chair is still just 6 cubes in low-poly style.
