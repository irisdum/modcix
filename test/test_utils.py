import geopandas as gpd
import rasterio

from modcx.utils import (
    convert_polygon_bbox,
    convert_str_encoded_date,
    create_mc_raster,
    find_allgeom_in_bbox,
    remove_intersected_bbox,
)


def test_convert_polygon_bbox():
    gdf = gpd.read_file(
        "/home/dumeuri/Documents/dataset/MODCiX_data/MODCiX_T31TCJ-CH_FR.shp"
    )
    geom = gdf["geometry"].iloc[0]
    square = convert_polygon_bbox(geom)
    assert square.area == 128 * 128
    assert geom.intersects(square)
    assert square.centroid == geom.centroid


def test_convert_str_encoded_date():
    date_str = "20140303"
    out = convert_str_encoded_date(date_str)
    assert out == 0


def test_create_mc_raster():
    gdf = gpd.read_file(
        "/home/dumeuri/Documents/dataset/MODCiX_data/MODCiX_T31TCJ-CH_FR.shp"
    )
    l_lines = [gdf.iloc[0]]
    geom = gdf["geometry"].iloc[0]
    square = convert_polygon_bbox(geom)
    out, transform = create_mc_raster(l_lines, bbox=square)
    print(out.shape)
    with rasterio.open(
        "output_raster.tif",
        "w",
        driver="GTiff",
        height=out.shape[1],
        width=out.shape[2],
        count=out.shape[0],
        dtype="uint16",
        crs=gdf.crs,
        transform=transform,
    ) as dst:
        dst.write(out)


def test_create_mc_raster_mgeom():
    gdf = gpd.read_file(
        "/home/dumeuri/Documents/dataset/MODCiX_data/MODCiX_T31TCJ-CH_FR.shp"
    )
    # l_lines=[gdf.iloc[0]]
    geom = gdf["geometry"].iloc[0]
    square = convert_polygon_bbox(geom)
    gpdf = find_allgeom_in_bbox(square, gdf)
    print(len(gpdf))
    out, transform = create_mc_raster(gpdf, bbox=square)
    print(out.shape)
    with rasterio.open(
        "mgeom_output_raster.tif",
        "w",
        driver="GTiff",
        height=out.shape[1],
        width=out.shape[2],
        count=out.shape[0],
        dtype="uint16",
        crs=gdf.crs,
        transform=transform,
    ) as dst:
        dst.write(out)


def test_remove_intesected_bbox():
    gdf = gpd.read_file(
        "/home/dumeuri/Documents/dataset/MODCiX_data/MODCiX_T31TCJ-CH_FR.shp"
    )
    # geom = gdf["geometry"].iloc[0]
    new_gdf = gdf.apply(
        lambda x: convert_polygon_bbox(x.geometry, 1280), axis=1
    )
    out = remove_intersected_bbox(new_gdf)
    assert len(new_gdf) >= len(out)
    print(len(new_gdf))
    print(len(out))
    print(type(out))
