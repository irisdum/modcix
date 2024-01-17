import geopandas as gpd
import hydra
from omegaconf import DictConfig

from modcx.utils import convert_polygon_bbox


@hydra.main(config_path="../config/", config_name="convert_bbox.yaml")
def convert_bbox(config: DictConfig):
    # open_shp
    gdf = gpd.read_file(config.input_shp)
    # extract bbox from a geometry
    gdf["geometry"] = gdf.apply(
        lambda x: convert_polygon_bbox(x.geometry, config.size), axis=1
    )
    final_path = config.input_shp.split(".")[0] + "_bbox.shp"
    print(final_path)
    gdf.to_file(final_path)


if __name__ == "__main__":
    convert_bbox()
