# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-11

First release on PyPI.

### Added

- `oriented_bounding_box` computes the PCA-aligned oriented bounding box of a set of 2D points.
- `pca_eigenvectors` returns the principal axes of a set of points.
- `obb_dimensions`, `obb_angle` and `polygon_from_obb` for working with bounding boxes.
- `geom_to_array` and `geom_to_unique_array` for turning shapely geometries (including
  `MultiPolygon`) into point arrays.
- Type hints and a `py.typed` marker.
- Example notebooks covering parcel dimensions, compactness and urban grid identification.

[Unreleased]: https://github.com/raphaellaude/geo-obb/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/raphaellaude/geo-obb/releases/tag/v0.1.0
