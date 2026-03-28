---
name: blenderclaw
description: >
  Generate 3D scenes and game assets in Blender from natural language descriptions.
  Use when: creating 3D scenes, generating game assets, building environments, making
  models, texturing objects, setting up lighting, rendering previews, or any Blender
  related 3D work. Triggers on: "create a scene", "build a 3D", "make a model",
  "generate assets", "blender", "3D scene", "game level", "low-poly", "medieval tavern",
  "sci-fi corridor", "render", "generate a room", "build me a".
metadata:
  {
    "openclaw": {
      "emoji": "🦞🎨",
      "requires": { "anyBins": ["blender"] },
      "install": [
        {
          "id": "brew-blender",
          "kind": "brew",
          "formula": "blender",
          "bins": ["blender"],
          "label": "Install Blender (brew)"
        }
      ]
    }
  }
---

# BlenderClaw — 3D Scene Generation

Generate complete 3D scenes in Blender from text descriptions.
Follow the workflow in AGENTS.md for the full step-by-step process.

## Quick Start

1. Detect Blender: `python {baseDir}/scripts/detect_blender.py`
2. Plan scene (generate manifest JSON)
3. Generate objects (bpy scripts run in Blender headless)
4. Assemble, light, validate, deliver

For presets: load `{baseDir}/assets/presets/{name}.json` and follow the workflow.

## Scene Manifest

The manifest is the central planning artifact.
Read `{baseDir}/references/scene-manifest.md` for the full schema.

Minimal example:
```json
{
  "scene_id": "my-scene",
  "style": { "aesthetic": "low-poly", "mood": "cozy", "palette": "warm earth tones" },
  "objects": [
    {
      "id": "floor_main",
      "type": "floor",
      "method": "procedural",
      "position": [0, 0, 0],
      "scale": [10, 10, 0.1],
      "materials": ["dark_wood"]
    }
  ],
  "lighting": { "mood": "warm", "time": "evening" }
}
```

## Object Generation

Write one standalone bpy script per object. Pattern:

```python
import bpy
import os

# Clear scene
bpy.ops.wm.read_factory_settings(use_empty=True)

# Create geometry
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 1))
obj = bpy.context.active_object
obj.name = "wall_north"

# Add material
mat = bpy.data.materials.new(name="wall_north__stone")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.4, 0.35, 0.3, 1.0)
bsdf.inputs["Roughness"].default_value = 0.85
obj.data.materials.append(mat)

# Save
output_path = os.environ.get("BLEND_OUTPUT", "/tmp/output.blend")
bpy.ops.wm.save_as_mainfile(filepath=output_path)
```

Run: `BLEND_OUTPUT=path/to/output.blend blender --background --python script.py`

Read `{baseDir}/references/bpy-guide-5x.md` for Blender 5.x specifics.
Read `{baseDir}/references/procedural-patterns.md` for common shapes and recipes.

## Assembly

```bash
python {baseDir}/scripts/merge_scenes.py \
  --manifest output/{scene_id}/manifest.json \
  --objects-dir output/{scene_id}/objects/ \
  --output output/{scene_id}/scene.blend
```

## Lighting

Read `{baseDir}/references/lighting-recipes.md` for mood-based lighting setups.
Write a lighting script and run on the assembled scene.

## Quality Validation

```bash
python {baseDir}/scripts/qa_checks.py output/{scene_id}/scene.blend \
  --manifest output/{scene_id}/manifest.json
```

Fix issues and re-validate. Max 3 rounds.

## Rendering & Delivery

```bash
# Render from 4 angles
python {baseDir}/scripts/render_scene.py \
  output/{scene_id}/scene.blend \
  --output output/{scene_id}/renders/

# Generate gallery HTML
python {baseDir}/scripts/generate_gallery.py \
  --renders output/{scene_id}/renders/ \
  --manifest output/{scene_id}/manifest.json \
  --output output/{scene_id}/gallery.html
```

## AI Generation (optional)

For complex organic objects, use external APIs instead of procedural bpy.
Read `{baseDir}/references/ai-gen-apis.md` for Meshy/Tripo/SD integration.

## Available Presets

| Name | Description |
|------|-------------|
| tavern | Low-poly medieval tavern, warm evening lighting |
| corridor | Sci-fi corridor, neon industrial |
| forest | Enchanted forest clearing, magical atmosphere |
| desert | Desert outpost, harsh midday sun |
| underwater | Underwater temple, bioluminescent |
