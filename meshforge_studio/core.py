"""Dependency-free mesh audit helpers. SPDX-License-Identifier: GPL-3.0-or-later."""
from collections import Counter
from math import isfinite


def uv_area(points):
    """Absolute signed shoelace area; not an overlap detector."""
    if len(points) < 3:
        return 0.0
    return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(points, points[1:]+points[:1]))) * 0.5


def audit(vertices, edges, faces, areas, uv_faces=None, eps=1e-10):
    """Audit indexed polygon topology and optional per-corner UV coordinates."""
    use = Counter()
    used_vertices = set()
    for face in faces:
        used_vertices.update(face)
        for a,b in zip(face, face[1:]+face[:1]):
            use[tuple(sorted((a,b)))] += 1
    edge_keys = [tuple(sorted(e)) for e in edges]
    stats = {
        'vertices': len(vertices), 'edges': len(edges), 'faces': len(faces),
        'triangles': sum(max(0,len(f)-2) for f in faces),
        'triangle_faces': sum(len(f)==3 for f in faces),
        'quads': sum(len(f)==4 for f in faces), 'ngons': sum(len(f)>4 for f in faces),
        'loose_vertices': len(set(range(len(vertices))) - used_vertices - {v for e in edges for v in e}),
        'loose_edges': sum(use[e]==0 for e in edge_keys),
        'boundary_edges': sum(use[e]==1 for e in edge_keys),
        'multi_face_edges': sum(use[e]>2 for e in edge_keys),
        'zero_area_faces': sum(not isfinite(a) or a<=eps for a in areas),
        'has_uv': uv_faces is not None,
        'uv_zero_area_faces': 0, 'uv_outside_01_faces': 0, 'uv_nonfinite_faces': 0,
    }
    if uv_faces is not None:
        for poly in uv_faces:
            if not all(isfinite(x) for p in poly for x in p):
                stats['uv_nonfinite_faces'] += 1
                continue
            stats['uv_zero_area_faces'] += uv_area(poly)<=eps
            stats['uv_outside_01_faces'] += any(x < -1e-6 or x > 1+1e-6 for p in poly for x in p)
    return stats
