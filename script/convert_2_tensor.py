from pathlib import Path

import geopandas as gpd
import hydra
import torch

from modcx.dataclass import CDInput
from modcx.read import open_raster, prepare_input_one_year


@hydra.main(config_path="../../config/", config_name="convert2tensor.yaml")
def main(config):
    assert Path(config.raster_dir).exists()
    gdf = gpd.read_file(config.geojson_file)
    suffix = ""
    for id_oe, line in gdf.iterrows():
        raster_path = Path(config.raster_dir).joinpath(f"label_{id_oe}.tif")
        assert raster_path.exists()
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
        out_y1 = prepare_input_one_year(
            s2_path=s2_path_y1, s1_path=s1_path_y1, geometry=line["geometry"]
        )
        out_y2 = prepare_input_one_year(
            s2_path=s2_path_y2, s1_path=s1_path_y2, geometry=line["geometry"]
        )
        raster = open_raster(raster_path=raster_path)
        item_cd = CDInput(year1=out_y1, year2=out_y2, raster=raster)
        if (out_y1 is not None) and (out_y2 is not None):
            torch.save(
                item_cd,
                Path(config.out_path).joinpath(f"tensor_{suffix}_{id_oe}.pt"),
            )
            print(f"Save tensor_{suffix}_{id_oe}.pt ")
        else:
            print(f"Unable to save tensor_{suffix}_{id_oe}.pt ")


if __name__ == "__main__":
    main()
