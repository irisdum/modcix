import geopandas as gpd
from pathlib import Path
import shutil
PATH_GEOJSON_CD="/gpfsdswork/projects/rech/wfi/ubc65oh/dataset/PASTIS_CD/pastis_T30UXV_clean.geojson"
PATH_DIR_Y1="/gpfsdswork/projects/rech/wfi/ubc65oh/dataset/PASTIS/OE"
PATH_DEST_Y1="/gpfsdswork/projects/rech/wfi/ubc65oh/dataset/PASTIS_CD/T30UXV/2019"
S2_TILE="30UXV"
import os
def extract_year_1_data():
    gdf=gpd.read_file(PATH_GEOJSON_CD)
    print(gdf)
    for idx,line in gdf.iterrows():
        idx_old=line['index']
        print(f"Current idx {idx} old {idx_old}")
        s2_path_loader=Path(PATH_DIR_Y1).joinpath(f"Sentinel2_{S2_TILE}_2019").rglob(f"*openEO_{idx_old}.nc")
        s1_path_loader=Path(PATH_DIR_Y1).joinpath(f"Sentinel1_ASCENDING_{S2_TILE}_2019").rglob(f"*openEO_{idx_old}.nc")
        s2_path=next(s2_path_loader)
        S1_path=next(s1_path_loader)
        #print(s2_path)
        Path(f"{PATH_DEST_Y1}/Sentinel2_clean_2019").mkdir(exist_ok=True)
        Path(f"{PATH_DEST_Y1}/Sentinel1_ASCENDING_clean_2019").mkdir(exist_ok=True)
        shutil.copyfile(s2_path,f"{PATH_DEST_Y1}/Sentinel2_clean_2019/openEO_{idx}.nc")
        shutil.copyfile(s2_path,f"{PATH_DEST_Y1}/Sentinel1_ASCENDING_clean_2019/openEO_{idx}.nc")
        print(f"Copied to {PATH_DEST_Y1}/Sentinel2_clean_2019/openEO_{idx}.nc")
if __name__ == "__main__":
    extract_year_1_data()