# geo-obb: Geographic Oriented Bounding Boxes

[![CI](https://github.com/raphaellaude/geo-obb/actions/workflows/ci.yml/badge.svg)](https://github.com/raphaellaude/geo-obb/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/geoobb)](https://pypi.org/project/geoobb/)

A lightweight set of utilities (with examples) for calculating oriented bounding boxes (OBBs)
of [shapely](https://shapely.readthedocs.io/) geometries. The box is aligned to the principal
axes of the geometry's vertices (a PCA), which makes it a fast way to get the length, width and
orientation of features like parcels or buildings.

## Installation

```bash
pip install geoobb
# or
uv add geoobb
```

## Usage

```python
import numpy as np
from shapely import affinity
from shapely.geometry import Polygon

from geoobb import (
    geom_to_unique_array,
    obb_angle,
    obb_dimensions,
    oriented_bounding_box,
    polygon_from_obb,
)

parcel = affinity.rotate(Polygon([(0, 0), (30, 0), (30, 10), (0, 10)]), 30)

obb = oriented_bounding_box(geom_to_unique_array(parcel))  # (4, 2) array of corners
obb_dimensions(obb)          # array([30., 10.])  -> [length, width]
np.degrees(obb_angle(obb))   # -150.0 (direction of the long edge; equivalent to 30° mod 180°)
polygon_from_obb(obb)        # shapely Polygon of the box
```

It works on a `geopandas.GeoSeries` with `.map`:

```python
obbs = gdf.geometry.map(geom_to_unique_array).map(oriented_bounding_box)
dims = obbs.map(obb_dimensions)
```

### API

| Function | Description |
| --- | --- |
| `geom_to_unique_array(geom)` | Unique exterior vertices of a geometry as an `(n, 2)` array |
| `geom_to_array(geom, omit_last=True)` | Exterior vertices of a geometry (polygon holes are ignored) |
| `oriented_bounding_box(pts)` | Corners of the OBB, counter-clockwise, first edge along the major axis |
| `obb_dimensions(obb)` | `[length, width]` of an OBB |
| `obb_angle(obb)` | Angle of the OBB's long edge, in radians |
| `polygon_from_obb(obb)` | The OBB as a shapely `Polygon` |
| `pca_eigenvectors(pts)` | Principal axes (a `2×2` rotation matrix, major axis first) |

Note that the PCA box is not guaranteed to be the *minimum-area* rotated rectangle; for that see
shapely's `minimum_rotated_rectangle`. It is aligned to the overall spread of the vertices
instead, which is often a better description of a feature's orientation.

## Applications

Some notes on what OBBs are useful for (see [`examples/`](examples)):

- Quickly assessing parcel dimensions - yes
- Determining the relationship to the street - maybe better? Would be interesting
- For analyzing the rotational correlation of geographic features - yes
- As a measure of compactness - no not really because the OBBs fit so snugly
- As a measure of longness - yes though what this is useful for dunno
- Improving the speed of spatial operations by reducing the false positive rate of rtree comparisons - yes but not worth the computational work to get to that point
- Classifying urban grid networks - yes
  - Which could be useful as a unit of analysis?
  - Or in identifying corridors that split communities?
  - Could look at the local spatial autocorrelation / homogeneity or heterogeneity of obb orientations to identify the "grid-y-ness" of areas as a measure of urban-ness
    - Perhaps this last application could be used to identify areas of development or track development intensity over time

## Development

This project uses [uv](https://docs.astral.sh/uv/).

```bash
uv sync                          # create .venv with dev dependencies
uv run pytest                    # run the tests
uv run ruff check . && uv run ruff format .

uv sync --group examples         # extra dependencies for the notebooks
uv run --group examples --with jupyterlab jupyter lab examples/
```

### Releasing

1. Bump `version` in `pyproject.toml` (`uv version --bump minor`) and move the
   `Unreleased` entries in [`CHANGELOG.md`](CHANGELOG.md) under the new version.
2. Merge to `main`, then create a GitHub release with a `vX.Y.Z` tag. The `Publish to PyPI` workflow builds and uploads the package using
   [trusted publishing](https://docs.pypi.org/trusted-publishers/), so configure a trusted
   publisher for `raphaellaude/geo-obb` (workflow `publish.yml`, environment `pypi`) on PyPI first.

## License

MIT
