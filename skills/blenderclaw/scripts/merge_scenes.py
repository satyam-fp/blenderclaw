#!/usr/bin/env python3
"""
Merge individual object .blend files into a single scene.

Usage:
    blender --background --python merge_scenes.py -- \
        --manifest path/to/manifest.json \
        --objects-dir path/to/objects/ \
        --output path/to/scene.blend

This script runs INSIDE Blender (via --python flag).
"""

import bpy
import json
import os
import sys
import math


def parse_args():
    """Parse arguments after the '--' separator."""
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []

    args = {}
    i = 0
    while i < len(argv):
        if argv[i] == "--manifest" and i + 1 < len(argv):
            args["manifest"] = argv[i + 1]
            i += 2
        elif argv[i] == "--objects-dir" and i + 1 < len(argv):
            args["objects_dir"] = argv[i + 1]
            i += 2
        elif argv[i] == "--output" and i + 1 < len(argv):
            args["output"] = argv[i + 1]
            i += 2
        else:
            i += 1
    return args


def main():
    args = parse_args()
    manifest_path = args.get("manifest")
    objects_dir = args.get("objects_dir")
    output_path = args.get("output")

    if not all([manifest_path, objects_dir, output_path]):
        print("Usage: blender --background --python merge_scenes.py -- --manifest M --objects-dir D --output O")
        sys.exit(1)

    with open(manifest_path) as f:
        manifest = json.load(f)

    # Start with clean scene
    bpy.ops.wm.read_factory_settings(use_empty=True)

    merged_count = 0
    missing = []

    for obj_def in manifest["objects"]:
        obj_id = obj_def["id"]
        blend_path = os.path.join(objects_dir, f"{obj_id}.blend")

        if not os.path.exists(blend_path):
            missing.append(obj_id)
            print(f"WARNING: Missing .blend for {obj_id}: {blend_path}")
            continue

        # Load all objects from the .blend file
        with bpy.data.libraries.load(blend_path) as (data_from, data_to):
            data_to.objects = data_from.objects
            data_to.materials = data_from.materials

        # Link objects to scene and apply manifest transforms
        for obj in data_to.objects:
            if obj is None:
                continue
            bpy.context.scene.collection.objects.link(obj)

            # Apply position from manifest
            pos = obj_def.get("position", [0, 0, 0])
            obj.location = (pos[0], pos[1], pos[2])

            # Apply rotation from manifest
            rot = obj_def.get("rotation", [0, 0, 0])
            obj.rotation_euler = (rot[0], rot[1], rot[2])

            # Apply scale from manifest
            scale = obj_def.get("scale", [1, 1, 1])
            obj.scale = (scale[0], scale[1], scale[2])

        merged_count += 1
        print(f"Merged: {obj_id}")

    # Save
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(output_path))

    result = {
        "status": "ok",
        "merged": merged_count,
        "missing": missing,
        "total_objects": len(bpy.data.objects),
        "output": output_path,
    }
    print(f"MERGE_RESULT: {json.dumps(result)}")


if __name__ == "__main__":
    main()
