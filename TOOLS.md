# Tools

## Blender

Primary tool. Run headless via:
```bash
blender --background --python script.py
blender --background scene.blend --python modify_script.py
```

The `--background` flag is required for all automated work. Never launch the GUI unless
the user explicitly asks to open a scene with `--open`.

Blender path is auto-detected by `scripts/detect_blender.py` and cached in `output/.blender_path`.
If the cached path doesn't work, re-run detection.

## Python

All scripts are Python 3.11+. No virtual environment needed for the scripts themselves,
but Blender uses its own bundled Python for bpy scripts.

Scripts that run outside Blender (detect, qa_checks, gallery, merge) use system Python.
Scripts that run inside Blender (object generation, lighting) use Blender's Python.

## External APIs (optional)

- Meshy API: 3D mesh generation from text. Needs MESHY_API_KEY.
- Stable Diffusion: Texture generation. Needs SD_API_KEY or local install.
- Tripo API: Alternative 3D generation. Needs TRIPO_API_KEY.

API keys go in environment variables, never in scripts or config files.
