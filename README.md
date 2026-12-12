# MeshForge Studio

An early-stage open-source Blender toolkit for game-ready meshes and UV workflows.

## v0.1.0 — Mesh Audit

Inspect selected base meshes without changing geometry. The report includes vertex/edge/face counts, estimated triangulated face counts, triangles/quads/n-gons, loose vertices and edges, boundary edges, edges shared by more than two faces, near-zero polygon areas, and active UV layer diagnostics (near-zero area, non-finite values, coordinates outside 0–1).

### Install

Target: Blender 4.2 or newer (legacy add-on install; Blender integration has not yet been tested). Download the repository using Code > Download ZIP, extract it, then ZIP the `meshforge_studio` directory with its folder name intact. In Blender choose Edit > Preferences > Add-ons > Install from Disk (or Install), choose the ZIP and enable MeshForge Studio.

In Object Mode select one or more meshes, press N in the 3D Viewport, open MeshForge, then click Audit Selected Meshes. A JSON report is copied to your clipboard and written to a new text block visible in Blender's Text Editor.

### Limitations

This is a base-mesh audit, not an evaluated modifier audit. Counts use local mesh data. The UV test does not detect overlaps, and outside-0–1 UVs may be intentional (UDIM or tiling). Open boundary edges may be normal for clothing or hair cards. Area thresholds are fixed and scale-dependent. No geometry is modified, and no platform-specific export compatibility is promised.

### Development

Run `python -m unittest discover -s tests -v` from the repository root. The pure Python core is tested separately from Blender. Integration testing inside Blender and real asset feedback are still needed.

## Roadmap

- [ ] Test on Blender 4.2 and newer with real meshes
- [ ] Add per-face diagnostic selection
- [ ] Add optional UV overlap analysis
- [ ] Add non-destructive hair card and cloth utilities

Contributions and reproducible bug reports are welcome. Do not upload proprietary models or textures without permission.

License: GPL-3.0-or-later. No affiliation with Blender Foundation or IMVU.
