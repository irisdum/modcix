"""
Main script which create raster data (labels for 2019,2020 and change labels) given geojson
"""
from pathlib import Path

import geopandas as gpd
import hydra
import rasterio
import shapely
import xarray
from omegaconf import DictConfig

from modcx.utils import create_mc_raster


@hydra.main(config_path="../config/", config_name="rasterize_cd.yaml")
def rasterize(config: DictConfig):
    gdf = gpd.read_file(config.label_polygons)
    bbox_gdf = gpd.read_file(config.bbox_geojson)
    crs = bbox_gdf.estimate_utm_crs()
    bbox_gdf = bbox_gdf.to_crs(crs)
    print(gdf["oso_2019"].unique())
    print(gdf["oso_2020"].unique())
    # out=bbox_gdf['geometry'].to_list()
    # print(out)
    # new_gdf=gdf.apply(lambda x: convert_polygon_bbox(x.geometry,1280),axis=1)
    # out=remove_intersected_bbox(new_gdf)
    # for idx, bbox in enumerate(out):
    i = 0
    Path(config.output_dir).mkdir(exist_ok=True)
    for idx, line in bbox_gdf.iterrows():
        print(f"i {i} idx {idx}")
        print(line.to_dict().keys())
        bbox = line["geometry"]
        gpdf = gdf[gdf["pastis_geom_idx"] == line["ID_PATCH"]]
        if len(gpdf) is not None:
            path_s2 = Path(config.path_s2).joinpath(f"openEO_{idx}_clip.nc")
            print(path_s2)
            if path_s2.exists():
                try:
                    ds = xarray.open_dataset(path_s2, engine="netcdf4")
                    out, transform = create_mc_raster(
                        gpdf, ds=ds, bbox=bbox, opt="cd"
                    )
                    geom = shapely.geometry.box(*ds.rio.bounds())
                    assert geom.intersects(bbox), f"Wrong match {bbox} {idx}"

                    if out is not None:
                        with rasterio.open(
                            Path(config.output_dir).joinpath(
                                f"label_{idx}.tif"
                            ),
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
                        print(f"Saved at {config.output_dir}")
                    else:
                        print(f"No label found at bbox {idx}")
                except RuntimeError:
                    print(f"Unable to open {path_s2}")
            else:
                print(f"No path found {path_s2}")
        else:
            print(f"No geometry for {idx}")
        i += 1


if __name__ == "__main__":
    rasterize()
