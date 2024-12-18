"""
Functions useful to use croprot. To read the data in practice
 other class hierachy could be employed. These dataclass and functions should be seen as an
  EXEMPLE of using CropRot data.
"""
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from einops import rearrange
from torch import Tensor


@dataclass
class MaskCR:
    mask_scl: Tensor | None
    mask_cld: Tensor | None


@dataclass
class SITS:
    sits: Tensor
    positions: Tensor
    mask: MaskCR


@dataclass
class CRItem:
    year1: SITS
    year2: SITS
    labels: Tensor


def create_dataset_csv(dataset_path: str, dataset_name: str):
    """
    create a csv which contains all files which ends with .pt in the
     directory dataset_path
    Parameters
    ----------
    dataset_path : directory containing all .pt files
    dataset_name : name in the output csv file

    Returns
    -------

    """
    iterate_items = Path(dataset_path).rglob("*.pt")
    l_files = []
    for _, path in enumerate(iterate_items):
        # print(path)
        l_files += [path]
    df = pd.DataFrame(l_files, columns=["path"])
    df.to_csv(Path(dataset_path).joinpath(f"{dataset_name}.csv"))


def from_dict2mask(input_dict) -> MaskCR:
    """

    Parameters
    ----------
    dict : with keys mask_cld,mask_nan and mask slc

    Returns
    -------

    """
    return MaskCR(
        mask_scl=rearrange(input_dict["mask_slc"], "c t h w -> t c h w "),
        mask_cld=rearrange(input_dict["mask_cld"], "c t h w -> t c h w"),
    )


def from_dict2sits(input_dict: dict) -> SITS:
    """

    Parameters
    ----------
    input_dict :

    Returns
    -------

    """
    mask = from_dict2mask(input_dict["mask"])
    return SITS(
        rearrange(input_dict["sits"], "c t h w -> t c h w"),
        positions=input_dict["doy"],
        mask=mask,
    )


def from_dict2cdinput(input_dict: dict) -> CRItem:
    """

    Parameters
    ----------
    input_dict : a dictionary which contains all information of CropRot

    Returns
    -------

    """
    year1 = from_dict2sits(input_dict["year1"])
    year2 = from_dict2sits(input_dict["year2"])
    return CRItem(year1=year1, year2=year2, labels=input_dict["raster"].long())
