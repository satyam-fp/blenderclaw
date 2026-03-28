# QA Checklist

What the `qa_checks.py` script validates, and what to fix when it fails.

## Checks

### 1. Floating Objects
**What:** Every object's lowest vertex should be at or below its expected resting surface.
**How:** For each object with a `ground_contact` constraint, check that `min(vertex.z) <= 0.01`.
**Fix:** Adjust the object's z-position so it sits on the ground.

### 2. Object Overlap
**What:** No two objects should occupy the same space.
**How:** Check bounding box intersections between all object pairs.
**Fix:** Move one object to a different position. Update the manifest.

### 3. Missing Materials
**What:** Every mesh object should have at least one material assigned.
**How:** Check `len(obj.data.materials) > 0` for all mesh objects.
**Fix:** Add a default material to objects missing one.

### 4. Poly Budget
**What:** Total scene polygon count should be under `meta.total_poly_budget`.
**How:** Sum `len(obj.data.polygons)` across all mesh objects.
**Fix:** Apply decimate modifier to high-poly objects, or regenerate with lower detail.

### 5. Scene Bounds
**What:** All objects should be within the scene's defined bounds.
**How:** Check that each object's bounding box falls within `world.bounds`.
**Fix:** Move or scale out-of-bounds objects.

### 6. Empty Scene
**What:** The scene should contain at least one mesh object.
**How:** Count mesh objects. If zero, something went wrong during generation.
**Fix:** Re-run object generation.

### 7. Naming Conventions
**What:** Object names should match their manifest IDs.
**How:** For each manifest object, check `bpy.data.objects.get(object_id)` exists.
**Fix:** Rename objects to match manifest IDs.

### 8. Scale Consistency
**What:** No object should have extreme scale values (< 0.001 or > 1000).
**How:** Check all three scale axes.
**Fix:** Apply scale (`Ctrl+A`) or regenerate.

## Output Format

The QA script outputs JSON:
```json
{
  "status": "pass" | "fail",
  "checks": {
    "floating_objects": { "status": "pass", "details": [] },
    "overlaps": { "status": "fail", "details": ["floor_main overlaps with wall_north"] },
    "missing_materials": { "status": "pass", "details": [] },
    "poly_budget": { "status": "pass", "total": 8420, "budget": 50000 },
    "scene_bounds": { "status": "pass", "details": [] },
    "empty_scene": { "status": "pass", "object_count": 12 },
    "naming": { "status": "pass", "details": [] },
    "scale": { "status": "pass", "details": [] }
  },
  "summary": "7/8 checks passed. 1 issue: overlapping objects."
}
```

## When Validation Fails

1. Read the failure details
2. Fix the specific issue (re-generate object, adjust position, add material)
3. Re-run merge if objects changed
4. Re-run QA
5. Max 3 rounds. After 3 failures, deliver with a note about remaining issues.
