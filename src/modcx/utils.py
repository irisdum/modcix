from typing import Literal

import geopandas
import numpy as np
import shapely
import xarray
from rasterio.features import geometry_mask
from shapely import Polygon
from torch import Tensor

FEATURES = ["Mow_1", "Mow_2", "Mow_3", "Mow_4"]
CST_NONE = 2**16 - 1
REF_DATE = np.datetime64("2014-03-03", "D")
FEATURES_CD = ["oso_2019", "oso_2020", "change"]


def convert_polygon_bbox(
    geom: shapely.geometry.polygon.Polygon, size: int = 1280
) -> shapely.geometry.polygon.Polygon:
    centro = geom.centroid
    half_length = size / 2
    xmin, ymin = centro.x - half_length, centro.y - half_length
    xmax, ymax = centro.x + half_length, centro.y + half_length

    # Create a square Polygon using the calculated vertices
    square = Polygon([(xmin, ymin), (xmin, ymax), (xmax, ymax), (xmax, ymin)])
    return square


def convert_str_encoded_date(date_str: str, reference_date=None) -> int:
    int_date = np.datetime64(
        f"{date_str[0:4]}-{date_str[4:6]}-{date_str[6:8]}"
    )
    if reference_date is None:
        reference_date = REF_DATE
    duration: np.timedelta64 = int_date - reference_date
    return duration.astype(int)


def collect_features_mow(line) -> list:
    mows = []
    for feat in FEATURES:
        mow = line[feat]
        if isinstance(mow, str):
            mow = mow.split("_")
            mows += [
                convert_str_encoded_date(mow[0]),
                convert_str_encoded_date(mow[1]),
            ]
        else:
            mows += [CST_NONE, CST_NONE]
    return mows


def collect_features_cd(line) -> list:
    """

    Parameters
    ----------
    line :

    Returns
    -------

    """

    features = [int(line[feat]) for feat in FEATURES_CD]
    assert set(features).issubset([0, 1] + [i for i in range(5, 14)])
    return features


def remove_intersected_bbox(gpdf: geopandas.GeoDataFrame) -> list:
    non_intersect_geom = []
    # print(gpdf)
    for current_geom in gpdf:
        # current_geom=line['geometries']
        intersecting = any(
            current_geom.intersects(geom) for geom in non_intersect_geom
        )
        if not intersecting:
            non_intersect_geom += [current_geom]
        else:
            pass
    return non_intersect_geom


def find_allgeom_in_bbox(
    bbox: Polygon, gpdf: geopandas.GeoDataFrame
) -> geopandas.GeoDataFrame:
    gpdf["intersects"] = gpdf.apply(
        lambda x: shapely.intersects(x.geometry, bbox), axis=1
    )
    return gpdf[gpdf["intersects"] == True]  # noqa


def create_mc_raster(
    gdf: geopandas.GeoDataFrame,
    ds: xarray.core.dataset.Dataset,
    bbox,
    opt: Literal["mow", "cd"] = "mow",
):
    """
    functions which given all vectorized labels returns raster data over the bbox using the xarray dataset geometry.
    Do not pay attention to opt=mow option ....
    Parameters
    ----------
    gdf : contains all the polygons
    ds : controls the output geometry
    bbox : bounding box
    opt :

    Returns
    -------

    """
    if opt == "mow":
        n_channels = len(FEATURES) * 2  # 2 dates per meadow dates
    else:
        n_channels = len(FEATURES_CD)
    # print(ds.crs)
    transform = ds.rio.transform()
    raster_array = np.zeros(
        (n_channels, ds.rio.shape[0], ds.rio.shape[1]), dtype="uint16"
    )

    for idx, line in gdf.iterrows():
        if opt == "mow":
            feats = collect_features_mow(line)  # list
        else:
            feats = collect_features_cd(line)
        intersected_geom = shapely.intersection(line["geometry"], bbox)

        mask = geometry_mask(
            [intersected_geom],
            out_shape=(ds.rio.shape[0], ds.rio.shape[1]),
            transform=transform,
            invert=True,
        )

        for idx, feat in enumerate(feats):
            # print(feat)
            mask[raster_array[idx, ...] > 0] = False
            raster_array[idx, ...] = (
                raster_array[idx, ...] + mask.astype("uint16") * feat
            )
            # print(np.unique(raster_array))
    if np.sum(raster_array) == 0:
        print(f"bounds {ds.rio.bounds()} {bbox.bounds}")
        return None, None
    return raster_array, transform


def spatial_split_sits(
    sits: Tensor, crop_size: int = 64
) -> tuple[Tensor, Tensor, Tensor, Tensor]:
    """
    This is not a really well implemented functions. But relevant to split a 128*128 images into 4 SITS.
    Parameters
    ----------
    sits : Two last dimensions correspond to spatial dimensions
    crop_size : the spatial size of the output patch

    Returns
    -------

    """
    if len(sits.shape) > 2:
        return (
            sits[..., :crop_size, :crop_size],
            sits[..., crop_size:, :crop_size],
            sits[..., crop_size:, crop_size:],
            sits[..., :crop_size, crop_size:],
        )
    elif len(sits.shape) == 2:
        return (
            sits[:crop_size, :crop_size],
            sits[crop_size:, :crop_size],
            sits[crop_size:, crop_size:],
            sits[:crop_size, crop_size:],
        )
    else:
        assert False, f"Unable to split tensor of shape {sits.shape}"
