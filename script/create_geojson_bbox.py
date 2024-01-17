import geopandas as gpd
import hydra
from omegaconf import DictConfig

from modcx.utils import convert_polygon_bbox, remove_intersected_bbox


@hydra.main(config_path="../config/", config_name="create_geojson_bbox.yaml")
def create_geojson(config: DictConfig):
    gdf = gpd.read_file(
        "/home/dumeuri/Documents/dataset/MODCiX_data/MODCiX_T31TCJ-CH_FR.shp"
    )
    new_gdf = gdf.apply(
        lambda x: convert_polygon_bbox(x.geometry, config.size), axis=1
    )
    out = remove_intersected_bbox(new_gdf)
    geo_df = gpd.GeoDataFrame(geometry=out)
    geo_df["Name"] = "T31TCJ"  # TODO change that
    geo_df = geo_df.set_crs(gdf.crs)
    print(geo_df.crs)
    geo_df = geo_df.to_crs(crs="EPSG:4326")
    print(gdf.crs)
    print(geo_df)
    geo_df.to_file(config.out_geojson, driver="GeoJSON")


if __name__ == "__main__":
    create_geojson()
