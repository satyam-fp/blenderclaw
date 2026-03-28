#!/usr/bin/env python3
"""
Run quality checks on a Blender scene.

Usage:
    blender --background scene.blend --python qa_checks.py -- --manifest path/to/manifest.json

This script runs INSIDE Blender (via --python flag).
"""

import bpy
import json
import sys
import math


def parse_args():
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
        else:
            i += 1
    return args


def check_floating_objects(manifest):
    """Check that objects with ground_contact constraint touch the ground."""
    issues = []
    for obj_def in manifest.get("objects", []):
        if "ground_contact" not in obj_def.get("constraints", []):
            continue
        obj = bpy.data.objects.get(obj_def["id"])
        if obj is None:
            continue
        if obj.type != 'MESH':
            continue
        # Get world-space bounding box
        bbox = [obj.matrix_world @ bpy.mathutils.Vector(corner) for corner in obj.bound_box]
        min_z = min(v.z for v in bbox)
        if min_z > 0.05:
            issues.append(f"{obj_def['id']} is floating (min_z={min_z:.3f})")
    return {"status": "pass" if not issues else "fail", "details": issues}


def check_overlaps():
    """Check for bounding box overlaps between objects."""
    issues = []
    mesh_objects = [obj for obj in bpy.data.objects if obj.type == 'MESH']

    for i, a in enumerate(mesh_objects):
        for b in mesh_objects[i + 1:]:
            # Simple AABB overlap check
            a_min = [min(c[j] for c in a.bound_box) * a.scale[j] + a.location[j] for j in range(3)]
            a_max = [max(c[j] for c in a.bound_box) * a.scale[j] + a.location[j] for j in range(3)]
            b_min = [min(c[j] for c in b.bound_box) * b.scale[j] + b.location[j] for j in range(3)]
            b_max = [max(c[j] for c in b.bound_box) * b.scale[j] + b.location[j] for j in range(3)]

            overlap = all(a_min[j] < b_max[j] and a_max[j] > b_min[j] for j in range(3))
            if overlap:
                issues.append(f"{a.name} overlaps with {b.name}")

    return {"status": "pass" if not issues else "fail", "details": issues}


def check_missing_materials():
    """Check that all mesh objects have at least one material."""
    issues = []
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and len(obj.data.materials) == 0:
            issues.append(f"{obj.name} has no material")
    return {"status": "pass" if not issues else "fail", "details": issues}


def check_poly_budget(manifest):
    """Check total polygon count against budget."""
    total_polys = sum(len(obj.data.polygons) for obj in bpy.data.objects if obj.type == 'MESH')
    budget = manifest.get("meta", {}).get("total_poly_budget", 50000)
    return {
        "status": "pass" if total_polys <= budget else "fail",
        "total": total_polys,
        "budget": budget,
    }


def check_scene_bounds(manifest):
    """Check that objects are within scene bounds."""
    bounds = manifest.get("world", {}).get("bounds", {})
    if not bounds:
        return {"status": "pass", "details": ["no bounds defined"]}

    issues = []
    x_range = bounds.get("x", [-100, 100])
    y_range = bounds.get("y", [-100, 100])
    z_range = bounds.get("z", [-100, 100])

    for obj in bpy.data.objects:
        if obj.type != 'MESH':
            continue
        loc = obj.location
        if not (x_range[0] <= loc.x <= x_range[1]):
            issues.append(f"{obj.name} x={loc.x:.1f} out of bounds {x_range}")
        if not (y_range[0] <= loc.y <= y_range[1]):
            issues.append(f"{obj.name} y={loc.y:.1f} out of bounds {y_range}")
        if not (z_range[0] <= loc.z <= z_range[1]):
            issues.append(f"{obj.name} z={loc.z:.1f} out of bounds {z_range}")

    return {"status": "pass" if not issues else "fail", "details": issues}


def check_empty_scene():
    """Check that the scene has at least one mesh object."""
    count = sum(1 for obj in bpy.data.objects if obj.type == 'MESH')
    return {"status": "pass" if count > 0 else "fail", "object_count": count}


def check_naming(manifest):
    """Check that manifest object IDs match Blender object names."""
    issues = []
    for obj_def in manifest.get("objects", []):
        obj_id = obj_def["id"]
        if bpy.data.objects.get(obj_id) is None:
            # Check if any object contains the ID (merged objects may have suffixes)
            found = any(obj_id in obj.name for obj in bpy.data.objects)
            if not found:
                issues.append(f"manifest object '{obj_id}' not found in scene")
    return {"status": "pass" if not issues else "fail", "details": issues}


def check_scale():
    """Check for extreme scale values."""
    issues = []
    for obj in bpy.data.objects:
        if obj.type != 'MESH':
            continue
        for axis, val in zip("XYZ", obj.scale):
            if abs(val) < 0.001 or abs(val) > 1000:
                issues.append(f"{obj.name} has extreme scale {axis}={val}")
    return {"status": "pass" if not issues else "fail", "details": issues}


def main():
    args = parse_args()
    manifest_path = args.get("manifest")

    manifest = {}
    if manifest_path:
        with open(manifest_path) as f:
            manifest = json.load(f)

    results = {
        "floating_objects": check_floating_objects(manifest),
        "overlaps": check_overlaps(),
        "missing_materials": check_missing_materials(),
        "poly_budget": check_poly_budget(manifest),
        "scene_bounds": check_scene_bounds(manifest),
        "empty_scene": check_empty_scene(),
        "naming": check_naming(manifest),
        "scale": check_scale(),
    }

    passed = sum(1 for r in results.values() if r["status"] == "pass")
    total = len(results)
    failed = [name for name, r in results.items() if r["status"] == "fail"]

    output = {
        "status": "pass" if passed == total else "fail",
        "checks": results,
        "summary": f"{passed}/{total} checks passed." + (f" Issues: {', '.join(failed)}." if failed else ""),
    }

    print(f"QA_RESULT: {json.dumps(output, indent=2)}")


if __name__ == "__main__":
    main()
