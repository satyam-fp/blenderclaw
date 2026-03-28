# Scene Manifest Schema

The scene manifest is a JSON file that describes everything about a scene.
The agent generates this as the first step, then uses it to drive all other steps.

## Full Schema

```json
{
  "scene_id": "string — unique ID, lowercase-hyphenated (e.g. 'medieval-tavern-001')",
  "style": {
    "aesthetic": "low-poly | realistic | stylized | voxel",
    "mood": "string — one-word mood (cozy, eerie, dramatic, serene, industrial)",
    "palette": "string — color description (warm earth tones, cool blues, neon)"
  },
  "world": {
    "units": "meters",
    "up_axis": "Z",
    "bounds": {
      "x": ["-5.0", "5.0"],
      "y": ["-5.0", "5.0"],
      "z": ["0.0", "4.0"]
    }
  },
  "objects": [
    {
      "id": "string — unique, snake_case (e.g. 'wall_north', 'table_main')",
      "name": "string — display name ('North Wall', 'Main Table')",
      "type": "string — category (wall, floor, ceiling, furniture, prop, nature, structural)",
      "method": "procedural | ai_gen",
      "position": [0.0, 0.0, 0.0],
      "rotation": [0.0, 0.0, 0.0],
      "scale": [1.0, 1.0, 1.0],
      "parent": "string | null — parent object ID for hierarchy",
      "materials": ["string — material name hints (stone, dark_wood, rusty_metal)"],
      "constraints": ["ground_contact", "wall_aligned", "centered"],
      "poly_budget": 500,
      "notes": "string — generation hints for the bpy script"
    }
  ],
  "lighting": {
    "mood": "warm | cool | dramatic | natural | neon | magical",
    "time": "morning | midday | evening | night | golden_hour",
    "key_direction": "string — where the main light comes from (window_west, overhead, campfire)",
    "ambient": "low | medium | high",
    "extras": ["string — additional lighting elements (candles, torches, neon_signs)"]
  },
  "camera": {
    "type": "interior_overview | exterior_wide | detail_closeup | isometric",
    "focal_length": 35,
    "target": [0.0, 0.0, 1.0]
  },
  "meta": {
    "total_poly_budget": 50000,
    "texture_resolution": 1024,
    "description": "string — the original user prompt"
  }
}
```

## Field Details

### object.method

- `procedural` — Generate via bpy scripting. Good for: walls, floors, basic furniture,
  geometric shapes, architectural elements. Fast and free.
- `ai_gen` — Generate via external API (Meshy, Tripo). Good for: characters, trees,
  animals, complex organic props. Slower and costs money.

The agent decides which method to use based on the object type. Simple geometry = procedural.
Complex organic = ai_gen. When in doubt, use procedural.

### object.constraints

- `ground_contact` — Object's lowest point should be at z=0 (or on a surface)
- `wall_aligned` — Object should be flush against a wall
- `centered` — Object should be at the center of the scene
- `hanging` — Object hangs from ceiling (z = ceiling height)

These are hints for the bpy script, not hard constraints.

### object.poly_budget

Target polygon count for this object. The QA script checks total scene polys
against `meta.total_poly_budget`. Individual objects should stay under their budget.

Guidelines:
- Simple wall/floor: 4-20 polys
- Basic furniture: 50-200 polys
- Detailed prop: 200-1000 polys
- Character/tree (AI gen): 2000-10000 polys

## Example: Medieval Tavern

```json
{
  "scene_id": "tavern-001",
  "style": {
    "aesthetic": "low-poly",
    "mood": "cozy",
    "palette": "warm earth tones"
  },
  "world": {
    "units": "meters",
    "up_axis": "Z",
    "bounds": { "x": [-5, 5], "y": [-5, 5], "z": [0, 4] }
  },
  "objects": [
    {
      "id": "floor_main",
      "name": "Tavern Floor",
      "type": "floor",
      "method": "procedural",
      "position": [0, 0, 0],
      "rotation": [0, 0, 0],
      "scale": [10, 10, 0.1],
      "parent": null,
      "materials": ["dark_wood_planks"],
      "constraints": [],
      "poly_budget": 4,
      "notes": "Simple plane, wood plank texture"
    },
    {
      "id": "wall_north",
      "name": "North Wall",
      "type": "wall",
      "method": "procedural",
      "position": [0, 5, 2],
      "rotation": [0, 0, 0],
      "scale": [10, 0.3, 4],
      "parent": null,
      "materials": ["rough_stone"],
      "constraints": [],
      "poly_budget": 8,
      "notes": "Cube scaled to wall dimensions"
    },
    {
      "id": "table_center",
      "name": "Center Table",
      "type": "furniture",
      "method": "procedural",
      "position": [0, 0, 0.4],
      "rotation": [0, 0, 0],
      "scale": [1.5, 0.8, 0.05],
      "parent": null,
      "materials": ["aged_wood"],
      "constraints": ["centered", "ground_contact"],
      "poly_budget": 100,
      "notes": "Table with 4 legs. Top is a flattened cube, legs are cylinders."
    },
    {
      "id": "fireplace",
      "name": "Stone Fireplace",
      "type": "structural",
      "method": "procedural",
      "position": [4.5, 0, 0],
      "rotation": [0, 0, 1.5708],
      "scale": [2, 0.6, 2.5],
      "parent": null,
      "materials": ["rough_stone", "soot_black"],
      "constraints": ["wall_aligned"],
      "poly_budget": 200,
      "notes": "Arched opening, mantle shelf on top"
    }
  ],
  "lighting": {
    "mood": "warm",
    "time": "evening",
    "key_direction": "fireplace",
    "ambient": "low",
    "extras": ["candles", "firelight"]
  },
  "camera": {
    "type": "interior_overview",
    "focal_length": 28,
    "target": [0, 0, 1.2]
  },
  "meta": {
    "total_poly_budget": 15000,
    "texture_resolution": 1024,
    "description": "A cozy low-poly medieval tavern with warm evening lighting"
  }
}
```
