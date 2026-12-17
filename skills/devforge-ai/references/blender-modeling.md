# Blender modeling
1. Identify deliverable (.blend, GLB, FBX, STL, OBJ), Blender version, target engine, scale, intended detail, style and references. Check for Blender executable or approved Blender integration before claiming direct editing is possible.
2. Preserve the source file; work in a separate output file. For new assets, organize collections, mesh/object names, origins and units. Prefer procedural bpy mesh/data APIs, using context-sensitive operators only when necessary. Keep modifiers non-destructive unless the export demands evaluated geometry.
3. Choose geometry suitable for the target: clean silhouette, intentional topology, normals, UVs and sensible triangle budget for realtime assets; test dimensions and watertightness when appropriate for printing. Avoid gratuitous subdivisions.
4. Build coherent PBR materials, texture paths and UVs. Use licensed/owned assets and avoid copying proprietary game assets. Test the appearance from multiple views.
5. For CLI tasks, use Blender's own Python runtime, not a generic Python interpreter. Verify installed version with `blender --version`; check matching bpy docs at https://docs.blender.org/api/. Use a fresh script and inspect it before running. For an existing file:
   `blender -b -Y input.blend --python-exit-code 1 --python task.py`
   For a new scene: `blender -b --factory-startup -Y --python-exit-code 1 --python task.py`.
   Use absolute output paths in scripts. Do not enable embedded auto-execution for untrusted .blend files.
6. Verify saved output exists and can reopen; inspect mesh counts, dimensions, normals, missing resources and preview renders. If Blender isn't available, deliver a clearly labeled script or instructions, not a fake .blend file.
