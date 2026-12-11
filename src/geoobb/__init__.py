"""Oriented bounding boxes for shapely geometries."""

from importlib.metadata import PackageNotFoundError, version

from geoobb.obb import (
    geom_to_array,
    geom_to_unique_array,
    obb_angle,
    obb_dimensions,
    oriented_bounding_box,
    pca_eigenvectors,
    polygon_from_obb,
)

try:
    __version__ = version("geoobb")
except PackageNotFoundError:  # pragma: no cover
    __version__ = "0.0.0"

__all__ = [
    "__version__",
    "geom_to_array",
    "geom_to_unique_array",
    "obb_angle",
    "obb_dimensions",
    "oriented_bounding_box",
    "pca_eigenvectors",
    "polygon_from_obb",
]
