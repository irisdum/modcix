import shutil
from pathlib import Path

import geopandas as gpd

S2_TILE = "31TFM"
PATH_GEOJSON_CD = f"/gpfsdswork/projects/rech/wfi/ubc65oh/dataset/PASTIS_CD/pastis_T{S2_TILE}_clean.geojson"
PATH_DIR_Y1 = "/gpfsdswork/projects/rech/wfi/ubc65oh/dataset/PASTIS/OE"
PATH_DEST_Y1 = (
    f"/gpfsdswork/projects/rech/wfi/ubc65oh/dataset/PASTIS_CD/T{S2_TILE}/2019"
)


def extract_year_1_data():
    gdf = gpd.read_file(PATH_GEOJSON_CD)
    print(gdf)
    for idx, line in gdf.iterrows():
        idx_old = line["oe_index"]
        print(f"Current idx {idx} old {idx_old}")
        assert Path(PATH_DIR_Y1).joinpath(f"Sentinel2_{S2_TILE}_2019").exists()
        s2_path = (
            Path(PATH_DIR_Y1)
            .joinpath(f"Sentinel2_{S2_TILE}_2019")
            .joinpath(f"openEO_{idx_old}.nc")
        )
        s1_path = (
            Path(PATH_DIR_Y1)
            .joinpath(f"Sentinel1_ASCENDING_{S2_TILE}_2019")
            .joinpath(f"openEO_{idx_old}.nc")
        )
        # print(s2_path)
        Path(f"{PATH_DEST_Y1}/Sentinel2_clean_2019").mkdir(
            exist_ok=True, parents=True
        )
        Path(f"{PATH_DEST_Y1}/Sentinel1_ASCENDING_clean_2019").mkdir(
            exist_ok=True, parents=True
        )
        if s2_path.exists():
            shutil.copyfile(
                s2_path, f"{PATH_DEST_Y1}/Sentinel2_clean_2019/openEO_{idx}.nc"
            )
        else:
            print(f"{s2_path} not exists")
        if s1_path.exists():
            shutil.copyfile(
                s1_path,
                f"{PATH_DEST_Y1}/Sentinel1_ASCENDING_clean_2019/openEO_{idx}.nc",
            )
        else:
            print(f"{s1_path} not exists")
        print(f"Copied to {PATH_DEST_Y1}/Sentinel2_clean_2019/openEO_{idx}.nc")


if __name__ == "__main__":
    extract_year_1_data()
