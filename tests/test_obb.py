import numpy as np
import pytest
from numpy.testing import assert_allclose, assert_array_almost_equal
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon

import geoobb
from geoobb import (
    geom_to_array,
    geom_to_unique_array,
    obb_angle,
    obb_dimensions,
    oriented_bounding_box,
    pca_eigenvectors,
    polygon_from_obb,
)

SQUARE = Polygon(((0, 0), (1, 0), (1, 1), (0, 1), (0, 0)))
RECTANGLE = Polygon(((0, 0), (2, 0), (2, 1), (0, 1), (0, 0)))
SHIFTED_SQUARE = Polygon(((0.5, 0.5), (1.5, 0.5), (1.5, 1.5), (0.5, 1.5), (0.5, 0.5)))
TRIANGLE = Polygon(((0, 0), (1, 0), (0, 1), (0, 0)))
LINE = LineString(((0, 0), (1, 1)))


def obb_of(geom):
    return oriented_bounding_box(geom_to_unique_array(geom))


def sorted_dims(geom):
    return np.sort(obb_dimensions(obb_of(geom)))


def test_version():
    assert isinstance(geoobb.__version__, str)


# geometry -> array


def test_geom_to_array_polygon_drops_closing_vertex():
    assert_array_almost_equal(geom_to_array(SQUARE), [[0, 0], [1, 0], [1, 1], [0, 1]])


def test_geom_to_array_keep_last():
    assert geom_to_array(SQUARE, omit_last=False).shape == (5, 2)


def test_geom_to_array_multipolygon():
    mp = MultiPolygon([SQUARE, affinity.translate(SQUARE, 5, 5)])
    assert geom_to_array(mp).shape == (8, 2)


def test_geom_to_array_ignores_holes():
    donut = Polygon(RECTANGLE.exterior.coords, [[(0.5, 0.25), (1.5, 0.25), (1, 0.75)]])
    assert geom_to_array(donut).shape == (4, 2)


@pytest.mark.parametrize(
    ("geom", "expected"),
    [
        (SQUARE, [[0, 0], [0, 1], [1, 0], [1, 1]]),
        (RECTANGLE, [[0, 0], [0, 1], [2, 0], [2, 1]]),
        (SHIFTED_SQUARE, [[0.5, 0.5], [0.5, 1.5], [1.5, 0.5], [1.5, 1.5]]),
        (TRIANGLE, [[0, 0], [0, 1], [1, 0]]),
        (LINE, [[0, 0], [1, 1]]),
    ],
)
def test_geom_to_unique_array(geom, expected):
    assert_array_almost_equal(geom_to_unique_array(geom), expected)


# PCA


def test_pca_eigenvectors_is_proper_rotation():
    rng = np.random.default_rng(0)
    for _ in range(50):
        pts = rng.normal(size=(20, 2)) * [5, 1]
        axes = pca_eigenvectors(pts)
        assert_allclose(axes @ axes.T, np.eye(2), atol=1e-12)
        assert np.linalg.det(axes) == pytest.approx(1.0)


def test_pca_eigenvectors_major_axis_first():
    pts = np.array([[0, 0], [10, 0], [10, 1], [0, 1]])
    axes = pca_eigenvectors(pts)
    assert abs(axes[0, 0]) == pytest.approx(1.0)


@pytest.mark.parametrize("bad", [np.zeros((0, 2)), np.zeros((3, 3)), np.zeros(4)])
def test_invalid_input_raises(bad):
    with pytest.raises(ValueError):
        oriented_bounding_box(bad)


# Oriented bounding box


@pytest.mark.parametrize(
    ("geom", "expected"),
    [
        (SQUARE, [1, 1]),
        (RECTANGLE, [2, 1]),
        (SHIFTED_SQUARE, [1, 1]),
        (LINE, [np.sqrt(2), 0]),
    ],
)
def test_obb_dimensions(geom, expected):
    assert_allclose(obb_dimensions(obb_of(geom)), expected, atol=1e-9)


def test_obb_dimensions_length_first():
    tall = affinity.rotate(RECTANGLE, 90, origin=(0, 0))
    assert_allclose(obb_dimensions(obb_of(tall)), [2, 1], atol=1e-9)


@pytest.mark.parametrize("angle", [0, 17, 30, 45, 60, 90, 123, 180, 271])
def test_rotated_rectangle_is_recovered(angle):
    rect = Polygon([(0, 0), (4, 0), (4, 1), (0, 1)])
    rotated = affinity.rotate(rect, angle, origin="centroid")
    box = polygon_from_obb(obb_of(rotated))
    assert box.area == pytest.approx(rotated.area)
    assert box.symmetric_difference(rotated).area == pytest.approx(0, abs=1e-9)


def test_obb_contains_geometry():
    rng = np.random.default_rng(42)
    pts = rng.normal(size=(200, 2)) @ np.array([[3, 1], [0, 0.5]]) + [100, -50]
    box = polygon_from_obb(oriented_bounding_box(pts))
    assert box.is_valid
    for p in pts:
        assert box.buffer(1e-9).contains(Point(p))


def test_obb_corners_counter_clockwise():
    rng = np.random.default_rng(1)
    for _ in range(20):
        pts = rng.normal(size=(10, 2))
        box = polygon_from_obb(oriented_bounding_box(pts))
        assert box.exterior.is_ccw


def test_obb_is_translation_invariant():
    moved = affinity.translate(RECTANGLE, 1e3, -2e3)
    assert_allclose(sorted_dims(moved), sorted_dims(RECTANGLE), atol=1e-9)


def test_obb_accepts_lists():
    box = oriented_bounding_box([[0, 0], [2, 0], [2, 1], [0, 1]])
    assert box.shape == (4, 2)


# OBB utilities


def test_polygon_from_obb():
    poly = polygon_from_obb(obb_of(RECTANGLE))
    assert isinstance(poly, Polygon)
    assert poly.area == pytest.approx(2.0)
    assert len(poly.exterior.coords) == 5


@pytest.mark.parametrize("degrees", [0, 30, 45, 75, 120])
def test_obb_angle(degrees):
    rect = Polygon([(0, 0), (4, 0), (4, 1), (0, 1)])
    rotated = affinity.rotate(rect, degrees, origin="centroid")
    angle = obb_angle(obb_of(rotated))
    # A box edge has no direction, so compare modulo pi.
    diff = (angle - np.radians(degrees)) % np.pi
    assert min(diff, np.pi - diff) == pytest.approx(0, abs=1e-9)


def test_obb_angle_returns_float():
    assert isinstance(obb_angle(obb_of(RECTANGLE)), float)


def test_works_with_geopandas():
    gpd = pytest.importorskip("geopandas")
    series = gpd.GeoSeries([SQUARE, RECTANGLE, TRIANGLE])
    dims = series.map(geom_to_unique_array).map(oriented_bounding_box).map(obb_dimensions)
    assert_allclose(dims[1], [2, 1], atol=1e-9)
