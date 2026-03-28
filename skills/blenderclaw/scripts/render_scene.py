#!/usr/bin/env python3
"""
Render a Blender scene from multiple camera angles.

Usage:
    blender --background scene.blend --python render_scene.py -- \
        --output path/to/renders/

This script runs INSIDE Blender (via --python flag).
"""

import bpy
import json
import math
import os
import sys


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []

    args = {"output": "renders/", "resolution": 1024, "samples": 64}
    i = 0
    while i < len(argv):
        if argv[i] == "--output" and i + 1 < len(argv):
            args["output"] = argv[i + 1]
            i += 2
        elif argv[i] == "--resolution" and i + 1 < len(argv):
            args["resolution"] = int(argv[i + 1])
            i += 2
        elif argv[i] == "--samples" and i + 1 < len(argv):
            args["samples"] = int(argv[i + 1])
            i += 2
        else:
            i += 1
    return args


# Camera angles: name, position, rotation (degrees), focal_length
CAMERA_ANGLES = [
    {
        "name": "front",
        "location": (0, -10, 5),
        "rotation": (65, 0, 0),
        "focal_length": 35,
    },
    {
        "name": "quarter",
        "location": (8, -8, 6),
        "rotation": (60, 0, 45),
        "focal_length": 35,
    },
    {
        "name": "top",
        "location": (0, 0, 15),
        "rotation": (0, 0, 0),
        "focal_length": 50,
    },
    {
        "name": "detail",
        "location": (3, -3, 2),
        "rotation": (75, 0, 30),
        "focal_length": 50,
    },
]


def setup_render(scene, resolution, samples):
    """Configure render settings."""
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = resolution
    scene.render.resolution_y = resolution
    scene.render.image_settings.file_format = 'PNG'
    scene.render.film_transparent = False


def render_angle(scene, angle, output_dir):
    """Create a camera at the given angle and render."""
    # Remove existing cameras
    for obj in bpy.data.objects:
        if obj.type == 'CAMERA' and obj.name.startswith("render_cam"):
            bpy.data.objects.remove(obj, do_unlink=True)

    # Create camera
    bpy.ops.object.camera_add(
        location=angle["location"],
        rotation=(
            math.radians(angle["rotation"][0]),
            math.radians(angle["rotation"][1]),
            math.radians(angle["rotation"][2]),
        ),
    )
    cam = bpy.context.active_object
    cam.name = "render_cam"
    cam.data.lens = angle["focal_length"]
    scene.camera = cam

    # Render
    output_path = os.path.join(output_dir, f"{angle['name']}.png")
    scene.render.filepath = os.path.abspath(output_path)
    bpy.ops.render.render(write_still=True)

    # Cleanup camera
    bpy.data.objects.remove(cam, do_unlink=True)

    return output_path


def main():
    args = parse_args()
    output_dir = args["output"]
    os.makedirs(output_dir, exist_ok=True)

    scene = bpy.context.scene
    setup_render(scene, args["resolution"], args["samples"])

    rendered = []
    for angle in CAMERA_ANGLES:
        print(f"Rendering: {angle['name']}...")
        path = render_angle(scene, angle, output_dir)
        rendered.append({"name": angle["name"], "path": path})
        print(f"  Saved: {path}")

    result = {
        "status": "ok",
        "renders": rendered,
        "resolution": args["resolution"],
        "samples": args["samples"],
    }
    print(f"RENDER_RESULT: {json.dumps(result)}")


if __name__ == "__main__":
    main()
