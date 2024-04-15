import logging
from pathlib import Path
from typing import Literal

import rasterio
import torch
from openeo_mmdc.dataset.dataclass import ItemTensorMMDC, OneMod
from pastis_eo.constant import REF_DATE, S1_BANDS, S2_BANDS
from pastis_eo.time import compute_delta
from rioxarray import rioxarray

from modcx.utils import spatial_split_sits

my_logger = logging.getLogger(__name__)


def prepare_input_one_year(s2_path, s1_path, geometry) -> ItemTensorMMDC:
    if s2_path is not None:
        s2_item = open_netcdf_pastis(
            s2_path, geometry=geometry, load_variable=S2_BANDS, mod="s2"
        )
    else:
        s2_item = [None] * 4
    if s1_path is not None:
        s1_item = open_netcdf_pastis(
            s1_path, geometry=geometry, load_variable=S1_BANDS, mod="s1"
        )
    else:
        s1_item = [None] * 4
    if (s2_item is not None) and (s1_item is not None):
        return [
            ItemTensorMMDC(s2=s2_item[i], s1_asc=s1_item[i])
            for i in range(len(s2_item))
        ]

    return None


def open_raster(raster_path, split_value: int = 64):
    with rasterio.open(raster_path) as file:
        array_raster = file.read().astype("int16")
        raster = torch.Tensor(array_raster).to(torch.int16)  # bands,h,w
    tuple_raster = spatial_split_sits(raster, crop_size=split_value)
    return tuple_raster


def open_netcdf_pastis(
    path_netcdf: str | Path,
    geometry,
    load_variable: list,
    mod: Literal["s2", "s1"] = "s1",
    max_cc: float = 0.3,
    split_value: int = 64,
):
    try:
        with rioxarray.open_rasterio(
            path_netcdf,
            chunks="auto",
            parallel=False,
            mask_and_scale=False,
            decode_times=True,
        ) as dataset:
            my_logger.debug(f"Dataset load {load_variable}")
            # dataset = dataset[load_variable]
            my_logger.debug(dataset["t"])
            if geometry is not None:
                dataset = dataset.rio.clip([geometry])
            if mod == "s2":
                max_pix_cc = dataset.sizes["x"] * dataset.sizes["y"] * max_cc
                ccp = dataset[["CLM"]].sum(dim=["x", "y"])
                ccp = ccp.compute()
                dataset = dataset.sel(
                    t=ccp.where(ccp["CLM"] < max_pix_cc, drop=True)["t"]
                )  # remove cloudy patch
                dataset = dataset.sel(
                    t=dataset.where(dataset["SCL"] != 0, drop=True)["t"]
                )  # remove no data
                dataset = dataset[load_variable]
                sits = torch.Tensor(dataset.astype("int16").to_array().values)
            else:
                dataset = dataset[load_variable]
                sits = torch.Tensor(dataset.to_array().values)
            assert sits.shape[-1] % split_value == 0
            time = torch.Tensor(
                [compute_delta(t, REF_DATE) for t in dataset["t"].values]
            )
            tuple_sits = spatial_split_sits(sits, crop_size=split_value)
            return [
                OneMod(sits=tuple_sits[i], doy=time)
                for i in range(len(tuple_sits))
            ]
    except ValueError:
        my_logger.debug("ERROR")
        return None
