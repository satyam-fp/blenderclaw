# Lighting Recipes

Mood-based lighting setups for common scene types. Each recipe is a bpy script
that runs on an already-assembled scene.

## Template

```python
import bpy
import math

# Don't clear scene, just add lights to existing scene
# Delete any existing lights first
for obj in bpy.data.objects:
    if obj.type == 'LIGHT':
        bpy.data.objects.remove(obj, do_unlink=True)

# Set world background
world = bpy.context.scene.world
if world is None:
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.01, 0.01, 0.02, 1.0)
bg.inputs["Strength"].default_value = 0.5
```

## Warm Evening (Tavern, Cabin, Fireplace)

```python
# Key: warm point light simulating fireplace
bpy.ops.object.light_add(type='POINT', location=(4.0, 0, 1.5))
fire = bpy.context.active_object
fire.name = "firelight"
fire.data.energy = 200
fire.data.color = (1.0, 0.6, 0.2)
fire.data.shadow_soft_size = 0.5

# Fill: dim ambient area light from above
bpy.ops.object.light_add(type='AREA', location=(0, 0, 3.5))
ambient = bpy.context.active_object
ambient.name = "ambient_fill"
ambient.data.energy = 30
ambient.data.color = (1.0, 0.85, 0.7)
ambient.data.size = 8

# Accent: small point lights for candles
candle_positions = [(-1, 2, 0.8), (1, -1.5, 0.8), (3, 2, 0.8)]
for i, pos in enumerate(candle_positions):
    bpy.ops.object.light_add(type='POINT', location=pos)
    candle = bpy.context.active_object
    candle.name = f"candle_{i}"
    candle.data.energy = 15
    candle.data.color = (1.0, 0.7, 0.3)
    candle.data.shadow_soft_size = 0.1

# World: very dark blue-black
bg.inputs["Color"].default_value = (0.005, 0.005, 0.015, 1.0)
bg.inputs["Strength"].default_value = 0.3
```

## Cool Neon (Sci-Fi Corridor)

```python
# Key: blue-white area lights along ceiling
for i in range(-4, 5, 2):
    bpy.ops.object.light_add(type='AREA', location=(i, 0, 2.8))
    strip = bpy.context.active_object
    strip.name = f"ceiling_strip_{i}"
    strip.data.energy = 80
    strip.data.color = (0.7, 0.85, 1.0)
    strip.data.size = 0.3
    strip.data.shape = 'RECTANGLE'
    strip.data.size_y = 4

# Accent: neon color spots
bpy.ops.object.light_add(type='POINT', location=(3, 2, 1.5))
neon1 = bpy.context.active_object
neon1.name = "neon_cyan"
neon1.data.energy = 50
neon1.data.color = (0.0, 0.9, 1.0)

bpy.ops.object.light_add(type='POINT', location=(-3, -2, 1.5))
neon2 = bpy.context.active_object
neon2.name = "neon_magenta"
neon2.data.energy = 50
neon2.data.color = (1.0, 0.0, 0.8)

# World: dark with slight blue tint
bg.inputs["Color"].default_value = (0.002, 0.005, 0.015, 1.0)
bg.inputs["Strength"].default_value = 0.2
```

## Natural Daylight (Outdoor, Forest)

```python
# Sun light
bpy.ops.object.light_add(type='SUN', location=(0, 0, 10))
sun = bpy.context.active_object
sun.name = "sun"
sun.data.energy = 5
sun.data.color = (1.0, 0.95, 0.85)
sun.data.angle = math.radians(2)
sun.rotation_euler = (math.radians(45), 0, math.radians(30))

# World: light blue sky
bg.inputs["Color"].default_value = (0.3, 0.5, 0.8, 1.0)
bg.inputs["Strength"].default_value = 1.0
```

## Dramatic (High Contrast)

```python
# Single strong spot light
bpy.ops.object.light_add(type='SPOT', location=(3, -3, 5))
key = bpy.context.active_object
key.name = "key_spot"
key.data.energy = 800
key.data.color = (1.0, 0.95, 0.9)
key.data.spot_size = math.radians(35)
key.data.spot_blend = 0.3
key.rotation_euler = (math.radians(40), 0, math.radians(30))

# Minimal fill
bpy.ops.object.light_add(type='AREA', location=(-4, 2, 3))
fill = bpy.context.active_object
fill.name = "fill"
fill.data.energy = 10
fill.data.color = (0.5, 0.6, 0.8)
fill.data.size = 3

# World: black
bg.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1.0)
bg.inputs["Strength"].default_value = 0.0
```

## Magical / Bioluminescent

```python
# Scattered colored point lights at varying heights
import random
random.seed(42)
colors = [
    (0.0, 0.8, 1.0),   # cyan
    (0.5, 0.0, 1.0),   # purple
    (0.0, 1.0, 0.5),   # green
    (1.0, 0.8, 0.0),   # gold
]
for i in range(12):
    pos = (random.uniform(-4, 4), random.uniform(-4, 4), random.uniform(0.3, 2.5))
    bpy.ops.object.light_add(type='POINT', location=pos)
    glow = bpy.context.active_object
    glow.name = f"glow_{i}"
    glow.data.energy = random.uniform(10, 40)
    glow.data.color = random.choice(colors)
    glow.data.shadow_soft_size = 0.3

# Dim ambient
bpy.ops.object.light_add(type='AREA', location=(0, 0, 4))
amb = bpy.context.active_object
amb.name = "ambient"
amb.data.energy = 5
amb.data.color = (0.3, 0.2, 0.5)
amb.data.size = 10

# World: dark purple
bg.inputs["Color"].default_value = (0.02, 0.01, 0.04, 1.0)
bg.inputs["Strength"].default_value = 0.3
```

## Harsh Midday (Desert)

```python
# Strong overhead sun
bpy.ops.object.light_add(type='SUN', location=(0, 0, 10))
sun = bpy.context.active_object
sun.name = "sun"
sun.data.energy = 8
sun.data.color = (1.0, 0.98, 0.9)
sun.data.angle = math.radians(1)
sun.rotation_euler = (math.radians(10), 0, 0)

# Hot fill from ground (simulating ground bounce)
bpy.ops.object.light_add(type='AREA', location=(0, 0, 0.1))
bounce = bpy.context.active_object
bounce.name = "ground_bounce"
bounce.data.energy = 15
bounce.data.color = (1.0, 0.85, 0.6)
bounce.data.size = 10
bounce.rotation_euler = (math.radians(180), 0, 0)

# World: washed out sky
bg.inputs["Color"].default_value = (0.6, 0.7, 0.9, 1.0)
bg.inputs["Strength"].default_value = 2.0
```
