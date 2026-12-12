"""Bake independent distance meshes for each piece of an animated S3O.

Requires meshoptimizer==0.2.30a0. This is an offline dependency only. The engine
switches between meshes and inherits animation through the original piece.
"""
from ctypes import POINTER, c_ubyte, c_uint, c_float, c_size_t

import meshoptimizer as mo
from meshoptimizer.simplifier import lib, SIMPLIFY_PRUNE
import numpy as np


# The pinned Python binding omits the ctypes signature for this entry point.
# Use the types in its meshoptimizer.h, in particular size_t for counts.
_U, _F = POINTER(c_uint), POINTER(c_float)
lib.meshopt_simplifyWithAttributes.argtypes = [
    _U, _U, c_size_t, _F, c_size_t, c_size_t, _F, c_size_t, _F, c_size_t,
    POINTER(c_ubyte), c_size_t, c_float, c_uint, _F,
]
lib.meshopt_simplifyWithAttributes.restype = c_size_t

# name, fraction of original triangles, maximum relative simplification error
LEVELS = (('mid_', .30, .03), ('far_', .08, .09))
WEIGHTS = np.array([.04, .04, .04, .12, .007], dtype=np.float32)


def topology(piece):
    """Join duplicated positions on faceted panels without crossing a paint boundary.

    The flat geometry generator emits an independent UV island per polygon.
    Treat the islands as a single solid for the collapse pass, then split them
    again for flat shading. Keep curved shells split along their original seams.
    """
    vertices = np.asarray(piece.verts, dtype=np.float32)
    faces = np.asarray(piece.tris, dtype=np.uint32)
    normals = vertices[faces, 3:6]
    flat = (normals == normals[:, :1]).all(axis=(1, 2))
    hard = np.unique(faces[flat])
    mapping = np.arange(len(vertices), dtype=np.uint32)
    stripe = np.floor(vertices[:, 6] * 16)
    keys = np.column_stack((vertices[hard, :3], stripe[hard]))
    _, first, inverse = np.unique(keys, axis=0, return_index=True, return_inverse=True)
    mapping[hard] = hard[first[inverse.reshape(-1)]]
    # Compact the buffer so the optimizer sees only the live seam vertices.
    used, indices = np.unique(mapping[faces].ravel(), return_inverse=True)
    attrs = vertices[:, 3:].copy()
    attrs[hard, :3] = 0
    attrs[hard, 3] = stripe[hard] / 16
    attrs[hard, 4] = 0
    anchors = np.isin(used, mapping[piece.lod_anchors])
    return vertices[used], attrs[used], indices.astype(np.uint32), anchors


def restore(vertices, attrs, faces):
    """Retain the source attributes on soft surfaces and re-face hard creases."""
    corners = vertices[faces]
    stripe = np.floor(corners[:, :, 6] * 16)
    if np.any(stripe != stripe[:, :1]):
        raise ValueError('Collapsed triangle crossed a material boundary')
    ab = corners[:, 1, :3] - corners[:, 0, :3]
    ac = corners[:, 2, :3] - corners[:, 0, :3]
    normal = np.cross(ab, ac)
    length = np.linalg.norm(normal, axis=1)
    valid = length > 1e-9
    normal /= np.maximum(length[:, None], 1e-9)
    hard = (attrs[faces, :3] == 0).all(axis=(1, 2))
    # An aggressive reduction can turn a small triangle away from its prior
    # normal. Re-face just that triangle rather than interpolate through zero.
    hard |= (normal * corners[:, :, 3:6].mean(axis=1)).sum(axis=1) <= 0
    hard &= valid
    keep, soft = np.unique(faces[valid & ~hard].ravel(), return_inverse=True)
    facets = corners[hard].copy()
    facets[:, :, 3:6] = normal[hard, None, :]
    # Each planar facet has an inset UV island in the same material stripe.
    facets[:, :, 6] = (stripe[hard] + [.24, .76, .50]) / 16
    facets[:, :, 7] = [.22, .22, .78]
    data = np.concatenate((vertices[keep], facets.reshape(-1, 8)))
    triangles = np.concatenate((soft, np.arange(len(keep), len(data)))).reshape(-1, 3)
    return data, triangles


def reduce_piece(vertices, attrs, indices, anchors, ratio, error):
    """Use quadric error plus source normals and UVs, preserving silhouette tips."""
    xyz = vertices[:, :3].copy()
    locks = np.zeros(len(vertices), dtype=np.uint8)
    locks[anchors] = 1
    locks[xyz.argmin(axis=0)] = 1
    locks[xyz.argmax(axis=0)] = 1
    target = min(len(indices), int(len(indices) * ratio / 3) * 3 + 6 * int(anchors.sum()))
    out = np.empty_like(indices)
    count = mo.simplify_with_attributes(
        out, indices, xyz, attrs, WEIGHTS, vertex_lock=locks,
        target_index_count=max(3, target),
        target_error=error, options=0 if anchors.any() else SIMPLIFY_PRUNE,
    )
    if count == 0:
        raise ValueError('Empty reduced piece')
    return restore(vertices, attrs, out[:count].reshape(-1, 3))


def build_lods(model):
    """Bake untransformed meshes under each joint, skipping empty effect markers."""
    totals = [0, 0, 0]

    def visit(piece):
        piece.children[:] = [c for c in piece.children if not c.name.startswith(('mid_', 'far_'))]
        for joint in piece.children:
            visit(joint)
        if not len(piece.tris):
            return
        totals[0] += len(piece.tris)
        source = topology(piece)
        for i, (prefix, ratio, error) in enumerate(LEVELS, 1):
            child = type(piece)(prefix + piece.name)
            child.verts, child.tris = reduce_piece(*source, ratio, error)
            piece.children.append(child)
            totals[i] += len(child.tris)
    visit(model)
    return totals
