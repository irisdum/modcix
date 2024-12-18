"""
Main script to generate .pt for change detection dataset from the openeo downloaded netcdf
"""
import logging
from pathlib import Path

import geopandas as gpd
import hydra
import rasterio
import torch
from geopandas import GeoDataFrame
from omegaconf import DictConfig

from modcx.dataclass import CDInput
from modcx.read import open_raster, prepare_input_one_year

my_logger = logging.getLogger(__name__)


def for_loop(
    id_oe: int,
    line: gpd.GeoSeries,
    config: DictConfig,
    gdf: GeoDataFrame,
    monthly: bool = False,
) -> str:
    """

    Parameters
    ----------
    id_oe : index of the ROI processed
    line : line related to the ROI
    config : config with information related to the dataset creation
    gdf :
    monthly :

    Returns
    -------

    """
    geom_row = gpd.GeoSeries(line["geometry"], crs=gdf.crs)
    utm_crs = geom_row.estimate_utm_crs()
    my_logger.debug(f"estimated crs is {utm_crs}")
    geom_row = geom_row.to_crs(utm_crs)
    Path(config.out_path).mkdir(exist_ok=True, parents=True)
    raster_path = Path(config.raster_dir).joinpath(f"label_{id_oe}.tif")
    if not raster_path.exists():
        return ""
    suffix = ""
    if config.load_s2:
        suffix += "s2"
        s2_path_y1 = Path(config.s2_dir_y1).joinpath(f"openEO_{id_oe}.nc")
        assert s2_path_y1.exists()
        s2_path_y2 = Path(config.s2_dir_y2).joinpath(f"openEO_{id_oe}.nc")
        assert s2_path_y2.exists()
    else:
        s2_path_y2 = None
        s2_path_y1 = None
    if config.load_s1:
        suffix += "_s1"
        s1_path_y2 = Path(config.s1_dir_y2).joinpath(f"openEO_{id_oe}.nc")
        assert s1_path_y2.exists()
        s1_path_y1 = Path(config.s1_dir_y1).joinpath(f"openEO_{id_oe}.nc")
        assert s1_path_y1.exists()
    else:
        s1_path_y1 = None
        s1_path_y2 = None
    print(f"path {s2_path_y1} \n {line} ")
    out_y1 = prepare_input_one_year(
        s2_path=s2_path_y1,
        s1_path=s1_path_y1,
        geometry=geom_row.iloc[0],
        monthly=monthly,
    )
    out_y2 = prepare_input_one_year(
        s2_path=s2_path_y2,
        s1_path=s1_path_y2,
        geometry=geom_row.iloc[0],
        monthly=monthly,
    )
    try:
        raster = open_raster(raster_path=raster_path)

    except (rasterio.errors.RasterioIOError, ValueError) as err:
        print(f"Issue raster {raster_path}, {err}")

        raster = None
    if (out_y1 is not None) and (out_y2 is not None) and (raster is not None):
        print(f"len {len(out_y1)}")
        for i in range(len(out_y1)):
            item_cd = CDInput(
                year1=out_y1[i], year2=out_y2[i], raster=raster[i]
            )
            pastis_id = line["ID_PATCH"]
            torch.save(
                item_cd,
                Path(config.out_path).joinpath(
                    f"tensor_{suffix}_{pastis_id}_idoe_{id_oe}_{i}.pt"
                ),
            )
            print(f"Save tensor_{suffix}_idoe_{id_oe}_{i}.pt")
        return f"tensor_{suffix}_idoe_{id_oe}_.pt"
    else:
        print(f"Unable to save tensor_{suffix}_{id_oe}.pt ")
        return ""


@hydra.main(config_path="../config/", config_name="convert2tensor.yaml")
def main(config):
    assert Path(config.raster_dir).exists()
    gdf = gpd.read_file(config.geojson_file)
    l_saved = []
    for id_oe, line in gdf.iterrows():
        l_saved += [
            for_loop(id_oe, line, config, gdf, monthly=config.monthly)
        ]  # [dask.delayed(for_loop)(id_oe,line,config,gdf)]
    # dask.compute(*l_saved)
    print(l_saved)


if __name__ == "__main__":
    main()
