# MeshForge Studio

Open-source Blender toolkit for game-ready mesh diagnostics, safe repair copies, UV workflows and curve-based hair cards.

## v0.2.0 — Toolset preview

| Tool | What it does |
| --- | --- |
| Mesh Audit | Reports base topology counts, n-gons, loose geometry, non-manifold multi-face edges, degenerate faces and basic active UV diagnostics. |
| Repair Copies | Makes independent mesh copies, optionally removes loose edges/vertices, merges nearby vertices and recalculates normals. |
| Pack UVs to New Map | Groups connected UV faces and packs their bounding boxes into separate grid cells with uniform scaling, preserving island proportions. |
| Generate Hair Cards | Converts open legacy Bezier or Poly curves to tapered quad ribbons with arc-length UVs. |

## Installation

Target: Blender 4.2+ (legacy add-on). Download the repository using Code > Download ZIP, extract it, then ZIP the `meshforge_studio` directory with its folder name intact. In Blender choose Edit > Preferences > Add-ons > Install from Disk (or Install), select the ZIP and enable MeshForge Studio. In the 3D Viewport, press N and open the MeshForge tab.

## Quick start

- **Audit:** in Object Mode select one or more meshes and click Audit Selected Meshes. The JSON report is copied to the clipboard and saved as a Blender text block.
- **Repair:** select meshes, choose cleanup options, then click Repair Copies. Inspect objects ending in `_MF_Repair`. Merge and normal recalculation are opt-in; shape-key meshes are skipped. The original geometry remains untouched. Check UV seams, weights and custom normals before export.
- **UV:** select a single-user mesh with an active UV map. Set cell padding, then click Pack UVs to New Map. A separate `MF_Packed` layer is created and activated. The original map remains available. This is a simple grid packer, not a maximum-density packing algorithm, and it does not correct overlaps within one island.
- **Hair:** add an open legacy Bezier or Poly curve and shape its path. In Object Mode select curves, set width, tip ratio and samples, then click Generate Hair Cards. Each supported spline creates a separate quad mesh with root-to-tip UV coordinates. Add your own material, texture and alpha mask. NURBS, closed splines and modern hair-curve objects are not supported.

## Limitations and safety

These are preview tools; integration inside Blender still needs validation. Audits inspect the base mesh, not modifiers. Area thresholds are scale-dependent. Boundary edges and UVs outside the 0–1 range can be intentional. UV packing relocates islands and is not suitable for an existing texture atlas without rebaking. Repair operations can change topology and attributes on copies. Hair ribbons are not collision-aware and may twist or intersect at extreme bends. No platform-specific export compatibility is guaranteed.

## Development

Run `python -m unittest discover -s tests -v`. GitHub Actions runs the dependency-free audit and geometry tests. Real Blender smoke tests and user feedback are still needed.

## Roadmap

- Validate on Blender 4.2 and newer with real assets.
- Add face-level diagnostic selection and UV overlap checks.
- Improve island packing and hair orientation controls.
- Explore non-destructive cloth sculpting tools.

See CONTRIBUTING.md for bug reports and patches. License: GPL-3.0-or-later. Not affiliated with Blender Foundation or IMVU.
