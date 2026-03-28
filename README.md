# BlenderClaw

An OpenClaw skill that turns natural language into 3D scenes in Blender.

Type a sentence. Get a game-ready `.blend` file.

```
You: "Create a low-poly medieval tavern with warm evening lighting"

BlenderClaw: Planning scene... 12 objects identified.
BlenderClaw: Generating meshes... [########..] 80%
BlenderClaw: Applying materials... lighting... validating...
BlenderClaw: Done! 12 objects, 8,420 polys. Gallery: output/tavern-001/gallery.html
```

## What It Does

BlenderClaw is an [OpenClaw](https://github.com/openclaw/openclaw) skill that teaches the agent how to:

- **Plan 3D scenes** from text descriptions (generates a structured scene manifest)
- **Generate meshes** via Blender's Python API (bpy) or AI 3D generation APIs
- **Create materials and textures** (procedural shader nodes or Stable Diffusion)
- **Set up lighting** based on mood and time of day
- **Validate quality** (no floating objects, no overlaps, proper materials)
- **Render and share** (multi-angle renders, shareable HTML gallery)

Works through any OpenClaw channel: Discord, WhatsApp, Telegram, CLI, or web.

## Prerequisites

- [OpenClaw](https://github.com/openclaw/openclaw) installed and running
- [Blender 5.x](https://www.blender.org/download/) on PATH
- Python 3.11+
- (Optional) ffmpeg for timelapse generation
- (Optional) Meshy/Stable Diffusion API keys for AI-generated assets

## Install

Copy the skill into your OpenClaw workspace:

```bash
cp -r blenderclaw/ ~/.openclaw/workspace/skills/blenderclaw/
```

Or install the full workspace for a dedicated BlenderClaw agent:

```bash
# Create a dedicated agent
openclaw agents add blenderclaw

# Copy workspace files
cp AGENTS.md SOUL.md IDENTITY.md USER.md TOOLS.md ~/.openclaw/workspace-blenderclaw/
cp -r skills/blenderclaw/ ~/.openclaw/workspace-blenderclaw/skills/blenderclaw/
```

Restart OpenClaw to pick up the skill:

```bash
openclaw gateway restart
```

## Usage

### Via any OpenClaw channel

Just ask:

> "Build me a low-poly medieval tavern with warm evening lighting"

The agent plans, generates, validates, and delivers a `.blend` file with a gallery.

### Presets

> "Use the tavern preset"

Available presets: `tavern`, `corridor`, `forest`, `desert`, `underwater`

### Iterating

> "Make the walls stone instead of wood"
> "Add a chandelier to the ceiling"
> "Make the lighting more dramatic"

The agent modifies the scene based on your feedback.

### Fast mode (procedural only)

> "Build a simple room with a table, no AI generation"

Skips external APIs, uses only bpy procedural generation. Faster, free, lower fidelity.

## Architecture

```
OpenClaw Agent (LLM)
    |
    |-- reads AGENTS.md, SOUL.md (persona + workflow)
    |-- reads blenderclaw/SKILL.md (3D capabilities)
    |
    |-- Plans scene (generates manifest JSON)
    |-- Writes bpy scripts
    |-- Runs: blender --background --python script.py
    |-- Runs: scripts/merge_scenes.py
    |-- Runs: scripts/qa_checks.py
    |-- Runs: scripts/render_scene.py
    |-- Runs: scripts/generate_gallery.py
    |
    |-- Delivers: .blend + gallery.html + renders
```

No custom orchestrator. OpenClaw IS the orchestrator. BlenderClaw provides the domain knowledge (how to write bpy scripts, plan scenes, validate quality) and the utility scripts.

## Project Structure

```
blenderclaw/
  README.md
  CLAUDE.md
  AGENTS.md                    # Agent operating instructions
  SOUL.md                      # Agent persona
  IDENTITY.md                  # Agent name/emoji/vibe
  USER.md                      # Target user profile
  TOOLS.md                     # Blender tool notes
  skills/
    blenderclaw/
      SKILL.md                 # Main skill definition
      scripts/
        detect_blender.py      # Find Blender on system
        render_scene.py        # Render .blend to images
        qa_checks.py           # Programmatic quality checks
        merge_scenes.py        # Merge multiple .blend files
        generate_gallery.py    # HTML gallery generator
      references/
        bpy-guide-5x.md       # Blender 5.x Python API
        scene-manifest.md      # Scene manifest JSON schema
        procedural-patterns.md # Common bpy generation recipes
        ai-gen-apis.md         # Meshy/Tripo/SD API reference
        lighting-recipes.md    # Lighting setup patterns
        qa-checklist.md        # Quality validation procedures
      assets/
        presets/               # Curated scene manifests
  docs/
    designs/                   # Design documents
  output/                      # Generated scenes (gitignored)
```

## Design

See [docs/designs/blenderclaw-v2-openclaw-native.md](docs/designs/blenderclaw-v2-openclaw-native.md) for the full design document.

## License

MIT
