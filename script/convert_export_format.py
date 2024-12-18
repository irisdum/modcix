"""
Main script to convert my initial dataset which used .pt in a CDInput format,
into a dataset with .pt which are dict, which from universal to use. This script was used to generate
the CropRot dataset available at https://zenodo.org/records/13880014
"""
from pathlib import Path

import torch

from modcx.dataclass import CDInput

PATH_DIR = "/home/ad/dumeuri/DeepChange/PASTIS_CD/PASTIS_CD/PASTIS_PT_MASK"
S2_TILE = "T30UXV"
OUT_DIR = (
    "/home/ad/dumeuri/DeepChange/PASTIS_CD/PASTIS_CD/PASTIS_PT_MASK_SHARE2"
)


def extract_mask(data):
    return {
        "mask_cld": data.s2.mask.mask_cld,
        "mask_nan": data.s2.mask.mask_nan,
        "mask_slc": data.s2.mask.mask_slc,
    }


def extract_one_year(data):
    return {
        "sits": data.s2.sits,
        "doy": data.s2.doy,
        "mask": extract_mask(data),
    }


def main():
    iter_tensor = Path(PATH_DIR).joinpath(S2_TILE).rglob("*.pt")
    Path(OUT_DIR).joinpath(S2_TILE).mkdir(parents=True, exist_ok=True)
    for path_tensor in iter_tensor:
        cd_input: CDInput = torch.load(path_tensor)
        print(path_tensor)
        out_dict = {
            "year1": extract_one_year(cd_input.year1),
            "year2": extract_one_year(cd_input.year2),
            "raster": cd_input.raster,
        }
        out_path = (
            Path(OUT_DIR).joinpath(S2_TILE).joinpath(path_tensor.stem + ".pt")
        )
        torch.save(out_dict, out_path)


if __name__ == "__main__":
    main()
