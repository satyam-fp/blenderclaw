# BlenderClaw

OpenClaw-native skill for 3D scene generation using Blender.

## Project Overview

BlenderClaw is an OpenClaw agent workspace + skill that generates 3D scenes from natural language. It leverages OpenClaw's orchestration, channels, and tool system. No custom orchestrator code. The LLM agent plans and executes tasks using the skill's scripts and reference docs.

## Architecture

- Workspace files (AGENTS.md, SOUL.md, etc.) define the agent's persona and workflow
- One skill (`skills/blenderclaw/`) provides all 3D capabilities
- Scripts in `scripts/` handle deterministic operations (rendering, QA, merging, gallery)
- Reference docs in `references/` teach the agent Blender 5.x patterns
- Presets in `assets/presets/` provide curated scene manifests

## Key Files

- `AGENTS.md` — Operating instructions and workflow
- `SOUL.md` — Agent persona and boundaries
- `skills/blenderclaw/SKILL.md` — Main skill definition
- `skills/blenderclaw/references/scene-manifest.md` — Scene manifest JSON schema
- `skills/blenderclaw/references/bpy-guide-5x.md` — Blender 5.x Python API guide

## Development

- Target: Blender 5.x (Python API)
- No custom Python framework. Scripts are standalone utilities.
- Test scripts by running them directly: `python scripts/qa_checks.py scene.blend`
- Test the skill by chatting with the OpenClaw agent

## Dependencies

- OpenClaw (runtime)
- Blender 5.x (on PATH)
- Python 3.11+
- ffmpeg (optional, for gallery timelapse)
- Meshy/Stable Diffusion API keys (optional, for AI generation)

## Design Docs

- Active: `docs/designs/blenderclaw-v2-openclaw-native.md`
- Archived (v1): `docs/archive/v1/`
