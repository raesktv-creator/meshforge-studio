"""Pure Python geometry utilities. SPDX-License-Identifier: GPL-3.0-or-later."""
from math import ceil, sqrt, isfinite
from collections import defaultdict


def uv_islands(faces, uv_faces):
    """Connect faces sharing a mesh edge AND matching corner UVs."""
    if len(faces) != len(uv_faces):
        raise ValueError("Face and UV counts differ")
    parents = list(range(len(faces)))
    def root(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i
    edges = {}
    for i, (face, uv) in enumerate(zip(faces, uv_faces)):
        if len(face) != len(uv) or not all(isfinite(x) for p in uv for x in p):
            raise ValueError("Invalid face UV coordinates")
        corners = [(v, tuple(round(x, 7) for x in p)) for v, p in zip(face, uv)]
        for a, b in zip(corners, corners[1:] + corners[:1]):
            key = tuple(sorted((a, b)))
            if key in edges:
                parents[root(i)] = root(edges[key])
            else:
                edges[key] = i
    groups = defaultdict(list)
    for i in range(len(faces)):
        groups[root(i)].append(i)
    return list(groups.values())


def pack_uv_grid(faces, uv_faces, margin=0.02):
    """Uniformly scale island bounding boxes into separate grid cells."""
    groups = uv_islands(faces, uv_faces)
    if not groups:
        return []
    if not 0 <= margin < 0.5:
        raise ValueError("Margin must be in [0, 0.5)")
    cols = ceil(sqrt(len(groups)))
    rows = ceil(len(groups) / cols)
    cell_w, cell_h = 1 / cols, 1 / rows
    pad = margin * min(cell_w, cell_h)
    boxes = []
    for group in groups:
        points = [p for i in group for p in uv_faces[i]]
        if not points:
            raise ValueError("Empty UV island")
        lo = tuple(min(p[k] for p in points) for k in (0,1))
        hi = tuple(max(p[k] for p in points) for k in (0,1))
        boxes.append((lo, (hi[0]-lo[0], hi[1]-lo[1])))
    w, h = max(b[1][0] for b in boxes), max(b[1][1] for b in boxes)
    scale = min((cell_w-2*pad)/w if w else float("inf"),
                (cell_h-2*pad)/h if h else float("inf"))
    if not isfinite(scale):
        scale = 1
    result = [None] * len(faces)
    for j, (group, (lo, size)) in enumerate(zip(groups, boxes)):
        center = ((j % cols + .5)*cell_w, (j // cols + .5)*cell_h)
        for i in group:
            result[i] = [tuple(center[k] + (p[k]-lo[k]-size[k]/2)*scale for k in (0,1))
                         for p in uv_faces[i]]
    return result


def _sub(a,b): return tuple(x-y for x,y in zip(a,b))
def _dot(a,b): return sum(x*y for x,y in zip(a,b))
def _mul(a,s): return tuple(x*s for x in a)
def _add(a,b): return tuple(x+y for x,y in zip(a,b))
def _norm(a): return sqrt(_dot(a,a))
def _unit(a):
    length = _norm(a)
    if length < 1e-10:
        raise ValueError("Zero length vector")
    return _mul(a, 1/length)


def hair_ribbon(points, width, tip_ratio=0.25):
    """Quad ribbon with arc-length UVs and a transported width axis."""
    if width <= 0 or not 0 < tip_ratio <= 1:
        raise ValueError("Invalid ribbon width or taper")
    clean = []
    for p in points:
        p = tuple(p)
        if len(p)!=3 or not all(isfinite(x) for x in p):
            raise ValueError("Invalid path point")
        if not clean or _norm(_sub(p,clean[-1])) > 1e-8:
            clean.append(p)
    if len(clean)<2:
        raise ValueError("A path requires at least two distinct points")
    lengths = [0.0]
    for a,b in zip(clean,clean[1:]):
        lengths.append(lengths[-1]+_norm(_sub(b,a)))
    verts, uv, faces = [], [], []
    side = None
    for i,p in enumerate(clean):
        incoming = _unit(_sub(p,clean[i-1])) if i else None
        outgoing = _unit(_sub(clean[i+1],p)) if i+1<len(clean) else None
        tangent = _add(incoming,outgoing) if incoming and outgoing else incoming or outgoing
        t = _unit(tangent if _norm(tangent)>1e-8 else outgoing)
        if side is not None:
            candidate = _sub(side,_mul(t,_dot(side,t)))
        else:
            candidate = (0,0,0)
        if _norm(candidate)<1e-8:
            axis = min(((1,0,0),(0,1,0),(0,0,1)),key=lambda a:abs(_dot(a,t)))
            candidate = _sub(axis,_mul(t,_dot(axis,t)))
        side = _unit(candidate)
        v = lengths[i]/lengths[-1]
        half = width*(1+(tip_ratio-1)*v)/2
        verts.extend((_sub(p,_mul(side,half)),_add(p,_mul(side,half))))
        uv.extend(((0,v),(1,v)))
        if i:
            faces.append((2*i-2,2*i-1,2*i+1,2*i))
    return verts, faces, uv
