"""
Functions for calculating the oriented bounding box (OBB) of geometries.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike
from shapely.geometry import MultiPolygon, Polygon
from shapely.geometry.base import BaseGeometry

__all__ = [
    "pca_eigenvectors",
    "oriented_bounding_box",
    "obb_dimensions",
    "polygon_from_obb",
    "obb_angle",
    "geom_to_array",
    "geom_to_unique_array",
]


def _as_points(pts: ArrayLike) -> np.ndarray:
    arr = np.asarray(pts, dtype=float)
    if arr.ndim != 2 or arr.shape[1] != 2:
        raise ValueError(f"Expected an (n, 2) array of points, got shape {arr.shape}")
    if arr.shape[0] == 0:
        raise ValueError("Cannot compute an oriented bounding box of zero points")
    return arr


def pca_eigenvectors(pts: ArrayLike) -> np.ndarray:
    """
    Returns the principal axes of a set of points.

    This is essentially a PCA on the points: the eigenvectors of their
    covariance matrix.

    Parameters
    ----------
    pts : array_like
        An ``(n, 2)`` array of points.

    Returns
    -------
    numpy.ndarray
        A ``(2, 2)`` rotation matrix whose rows are the orthonormal principal
        axes, major axis first. The determinant is always ``+1`` so the axes
        never mirror the input.
    """
    arr = _as_points(pts)
    ca = np.atleast_2d(np.cov(arr, y=None, rowvar=False, bias=True))
    # The covariance matrix is symmetric, so ``eigh`` guarantees real,
    # orthonormal eigenvectors (sorted by ascending eigenvalue).
    _, vect = np.linalg.eigh(ca)
    axes = np.transpose(vect)[::-1].copy()  # major axis first
    if np.linalg.det(axes) < 0:
        axes[1] = -axes[1]

    return axes


def oriented_bounding_box(pts: ArrayLike) -> np.ndarray:
    """
    Returns the oriented bounding box of a set of points.

    Based on `Create the Oriented Bounding-box (OBB) with Python and NumPy
    <https://stackoverflow.com/questions/32892932/create-the-oriented-bounding-box-obb-with-python-and-numpy>`_.

    Parameters
    ----------
    pts : array_like
        An ``(n, 2)`` array of points.

    Returns
    -------
    numpy.ndarray
        A ``(4, 2)`` array of the box's corners in counter-clockwise order.
        The first edge runs along the major axis.
    """
    arr = _as_points(pts)
    tvect = pca_eigenvectors(arr)
    # tvect is orthonormal, so its inverse is its transpose.
    rot_arr = np.dot(arr, tvect.T)

    mina = np.min(rot_arr, axis=0)
    maxa = np.max(rot_arr, axis=0)
    diff = (maxa - mina) * 0.5

    center = mina + diff

    half_w, half_h = diff
    corners = np.array(
        [
            center + [-half_w, -half_h],
            center + [half_w, -half_h],
            center + [half_w, half_h],
            center + [-half_w, half_h],
        ]
    )

    return np.dot(corners, tvect)


# OBB utilities


def obb_dimensions(obb: ArrayLike) -> np.ndarray:
    """
    Returns the side lengths of an oriented bounding box (Euclidean distance).

    Parameters
    ----------
    obb : array_like
        A ``(4, 2)`` array of corners, as returned by
        :func:`oriented_bounding_box`.

    Returns
    -------
    numpy.ndarray
        The lengths of the first two edges, ``[|ab|, |bc|]``. For boxes from
        :func:`oriented_bounding_box` this is ``[length, width]``.
    """
    a, b, c, _ = np.asarray(obb, dtype=float)
    return np.array([np.linalg.norm(b - a), np.linalg.norm(c - b)])


def polygon_from_obb(obb: ArrayLike) -> Polygon:
    """
    Returns a shapely ``Polygon`` from the corners of an oriented bounding box.

    Parameters
    ----------
    obb : array_like
        A ``(4, 2)`` array of corners.
    """
    obb = np.asarray(obb, dtype=float)
    return Polygon(np.vstack((obb, obb[0])))


def obb_angle(obb: ArrayLike) -> float:
    """
    Returns the angle, in radians, of the long edge of an oriented bounding box.

    The angle is measured counter-clockwise from the positive x-axis and lies
    in ``(-pi, pi]``.

    Parameters
    ----------
    obb : array_like
        A ``(4, 2)`` array of corners.
    """
    obb = np.asarray(obb, dtype=float)
    distances = [np.linalg.norm(obb[i] - obb[(i + 1) % 4]) for i in range(4)]
    long_edge_index = int(np.argmax(distances))
    p1, p2 = obb[long_edge_index], obb[(long_edge_index + 1) % 4]
    long_edge_vector = p2 - p1

    return float(np.arctan2(long_edge_vector[1], long_edge_vector[0]))


# Geometry utilities


def geom_to_array(geom: BaseGeometry, omit_last: bool = True) -> np.ndarray:
    """
    Returns the exterior coordinates of a geometry as an ``(n, 2)`` array.

    Parameters
    ----------
    geom : shapely geometry
        A ``Polygon``, ``MultiPolygon`` or any geometry exposing ``coords``
        (e.g. ``LineString``).
    omit_last : bool, default True
        Drop the last coordinate of each ring / sequence. For polygons this
        removes the duplicated closing vertex.
    """
    n = -1 if omit_last else None
    if isinstance(geom, Polygon):
        return np.array(geom.exterior.coords[:n])
    elif isinstance(geom, MultiPolygon):
        return np.vstack([np.array(p.exterior.coords[:n]) for p in geom.geoms])
    return np.array(geom.coords[:n])


def geom_to_unique_array(geom: BaseGeometry) -> np.ndarray:
    """
    Returns the unique vertices of a geometry, ready for
    :func:`oriented_bounding_box`.

    All coordinates are kept (no closing vertex is dropped first), so open
    geometries such as ``LineString`` keep their end point.

    Parameters
    ----------
    geom : shapely geometry
    """
    arr = geom_to_array(geom, omit_last=False)
    return np.unique(arr, axis=0)
