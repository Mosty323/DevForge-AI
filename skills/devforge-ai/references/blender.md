# Blender

## Specialist skills first
The full DevForge installation adds 28 EL4CTEO `blender-*` skills next to this one. When `blender-core` is available, read it and the one specialist that fits, and use the sections below only for gaps. They need Blender 5.2 LTS or 5.3, so check the version first. Their tool runner explains itself with `--list`, `--which` and `--tool NAME -- --help`; read its exit status and JSON result. For an older Blender use the matching bpy API.

## Preparation
- Settle the deliverable (.blend, GLB, FBX, STL, OBJ, image, video), Blender version, target engine, scale, style, level of detail and references. Check for a Blender executable or integration before promising direct edits.
- Keep the source file intact and write to a separate output file with absolute paths.
- Use Blender's own Python runtime and a fresh script that you have read. Never enable embedded auto-execution for untrusted .blend files.

```sh
blender -b -Y input.blend --python-exit-code 1 --python task.py
blender -b --factory-startup -Y --python-exit-code 1 --python task.py
```

The first line edits an existing file, the second starts a new scene. References: https://docs.blender.org/api/ and https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html

## Modeling
- Organize collections, names, origins and units. Prefer the bpy data API; use context-sensitive operators only when necessary. Keep modifiers non-destructive unless the export needs evaluated geometry.
- Aim for a clean silhouette, intentional topology, correct normals and UVs, and a sensible triangle budget for realtime. Check dimensions and watertightness for printing.
- Build coherent PBR materials from licensed or owned textures and look at them from several views.

## Scene, animation and rendering
- Settle aspect ratio, framing, frame range, frame rate, renderer and performance budget. Render a cheap representative frame first and judge silhouette, materials, exposure and composition before raising resolution or samples.
- Use named objects, clear keyframes, fitting interpolation and readable timing. Check key frames for continuity and test rig deformation.
- Render long animations as image sequences so they can resume; encode only if requested. Do not assume a GPU.

## Export and check
- Check unit scale, axes, modifiers, texture packaging, animation and bone compatibility. Confirm the exporter API of the installed version.
- Reopen the saved file, reimport a copy of the export, and inspect mesh counts, dimensions, normals, missing resources and preview renders.
- Without Blender, deliver a clearly labeled script or instructions, never a fake .blend file.
