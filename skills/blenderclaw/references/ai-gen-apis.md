# AI 3D Generation APIs

For complex organic objects that are hard to generate procedurally (characters,
trees, animals, detailed props), use external AI generation APIs.

## When to Use AI Gen vs Procedural

| Object Type | Method | Why |
|-------------|--------|-----|
| Walls, floors, ceilings | Procedural | Simple geometry, bpy handles perfectly |
| Basic furniture (table, chair, shelf) | Procedural | Well-defined shapes, see procedural-patterns.md |
| Stairs, doors, windows | Procedural | Architectural primitives |
| Trees, plants | AI gen | Organic branching, leaf detail |
| Characters, creatures | AI gen | Complex topology |
| Rocks, terrain | Either | Simple rocks = procedural, detailed = AI gen |
| Weapons, tools | AI gen | Complex detail, hard to script |
| Food, small props | AI gen | Organic shapes |

## Meshy API

Text-to-3D mesh generation. Best quality for game-ready assets.

### Setup
Requires `MESHY_API_KEY` environment variable.
Sign up at https://www.meshy.ai

### Usage

```python
import requests
import os
import time

MESHY_API_KEY = os.environ["MESHY_API_KEY"]
BASE_URL = "https://api.meshy.ai/openapi/v2"

def generate_mesh(prompt, art_style="low-poly", topology="quad"):
    """Generate a 3D mesh from text. Returns the download URL."""

    # Create task
    resp = requests.post(
        f"{BASE_URL}/text-to-3d",
        headers={"Authorization": f"Bearer {MESHY_API_KEY}"},
        json={
            "mode": "refine",
            "prompt": prompt,
            "art_style": art_style,
            "topology": topology,
            "target_polycount": 5000,
        }
    )
    resp.raise_for_status()
    task_id = resp.json()["result"]

    # Poll for completion
    while True:
        status = requests.get(
            f"{BASE_URL}/text-to-3d/{task_id}",
            headers={"Authorization": f"Bearer {MESHY_API_KEY}"}
        ).json()

        if status["status"] == "SUCCEEDED":
            return status["model_urls"]["glb"]
        elif status["status"] == "FAILED":
            raise Exception(f"Meshy generation failed: {status.get('error')}")

        time.sleep(5)

def download_mesh(url, output_path):
    """Download the generated mesh file."""
    resp = requests.get(url)
    resp.raise_for_status()
    with open(output_path, "wb") as f:
        f.write(resp.content)
```

### Import into Blender

```python
import bpy

# Import GLB
bpy.ops.import_scene.gltf(filepath="/path/to/mesh.glb")

# The imported object is now in the scene
obj = bpy.context.selected_objects[0]
obj.name = "ai_generated_tree"

# Save as .blend
bpy.ops.wm.save_as_mainfile(filepath="/path/to/output.blend")
```

### Cost
- ~$0.10-0.30 per generation (varies by plan)
- Generation time: 1-3 minutes

## Stable Diffusion (Textures)

Generate texture images for materials. Use when procedural colors aren't enough.

### Usage with AUTOMATIC1111 API

```python
import requests
import base64

def generate_texture(prompt, width=1024, height=1024, sd_url="http://localhost:7860"):
    """Generate a texture image via Stable Diffusion."""
    resp = requests.post(
        f"{sd_url}/sdapi/v1/txt2img",
        json={
            "prompt": f"seamless tileable texture, {prompt}, game asset, PBR",
            "negative_prompt": "text, watermark, signature, blurry",
            "width": width,
            "height": height,
            "steps": 30,
            "cfg_scale": 7,
            "sampler_index": "DPM++ 2M",
            "tiling": True,
        }
    )
    resp.raise_for_status()
    img_data = base64.b64decode(resp.json()["images"][0])
    return img_data

# Save texture
texture_data = generate_texture("rough stone wall, medieval")
with open("stone_texture.png", "wb") as f:
    f.write(texture_data)
```

### Apply texture in Blender

```python
import bpy

# Create material with image texture
mat = bpy.data.materials.new(name="stone_textured")
mat.use_nodes = True
nodes = mat.node_tree.nodes
links = mat.node_tree.links

bsdf = nodes["Principled BSDF"]

# Add image texture node
tex_node = nodes.new("ShaderNodeTexImage")
tex_node.image = bpy.data.images.load("/path/to/stone_texture.png")
links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])

# Add UV mapping
coord = nodes.new("ShaderNodeTexCoord")
mapping = nodes.new("ShaderNodeMapping")
links.new(coord.outputs["UV"], mapping.inputs["Vector"])
links.new(mapping.outputs["Vector"], tex_node.inputs["Vector"])

obj.data.materials.append(mat)
```

## Tripo API

Alternative to Meshy. Similar text-to-3D workflow.

### Setup
Requires `TRIPO_API_KEY` environment variable.
Sign up at https://www.tripo3d.ai

### Usage

```python
import requests
import os
import time

TRIPO_API_KEY = os.environ["TRIPO_API_KEY"]

def generate_tripo(prompt):
    resp = requests.post(
        "https://api.tripo3d.ai/v2/openapi/task",
        headers={"Authorization": f"Bearer {TRIPO_API_KEY}"},
        json={
            "type": "text_to_model",
            "prompt": prompt,
            "model_version": "v2.0-20240919",
        }
    )
    resp.raise_for_status()
    task_id = resp.json()["data"]["task_id"]

    while True:
        status = requests.get(
            f"https://api.tripo3d.ai/v2/openapi/task/{task_id}",
            headers={"Authorization": f"Bearer {TRIPO_API_KEY}"}
        ).json()

        if status["data"]["status"] == "success":
            return status["data"]["output"]["model"]
        elif status["data"]["status"] == "failed":
            raise Exception("Tripo generation failed")

        time.sleep(5)
```

## Cost Summary

| Provider | Per Generation | Time | Best For |
|----------|---------------|------|----------|
| Meshy | $0.10-0.30 | 1-3 min | Game-ready 3D meshes |
| Tripo | $0.05-0.20 | 1-2 min | Quick 3D meshes |
| SD (local) | Free | 10-30s | Textures |
| SD (cloud) | $0.01-0.05 | 5-15s | Textures |

## When to Fall Back to Procedural

If an API call fails (timeout, rate limit, auth error), fall back to a
procedural placeholder. Log the failure and tell the user:
"Used a placeholder for {object} because {reason}. You can retry later."
