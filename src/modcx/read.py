import logging
from pathlib import Path
from typing import Literal

import rasterio
import torch
from openeo_mmdc.dataset.dataclass import ItemTensorMMDC, OneMod
from pastis_eo.constant import REF_DATE, S1_BANDS, S2_BANDS
from pastis_eo.time import compute_delta
from rioxarray import rioxarray

my_logger = logging.getLogger(__name__)


def prepare_input_one_year(s2_path, s1_path, geometry) -> ItemTensorMMDC:
    if s2_path is not None:
        s2_item = open_netcdf_pastis(
            s2_path, geometry=geometry, load_variable=S2_BANDS
        )
    else:
        s2_item = None
    if s1_path is not None:
        s1_item = open_netcdf_pastis(
            s1_path, geometry=geometry, load_variable=S1_BANDS
        )
    else:
        s1_item = None
    return ItemTensorMMDC(s2=s2_item, s1_asc=s1_item)


def open_raster(raster_path):
    with rasterio.open(raster_path) as file:
        array_raster = file.read().astype("int16")
        raster = torch.Tensor(array_raster).to(torch.int16)  # bands,h,w
    return raster


def open_netcdf_pastis(
    path_netcdf: str | Path,
    geometry,
    load_variable: list,
    mod: Literal["s2", "s1"] = "s1",
    max_cc: float = 0.3,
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
            time = torch.Tensor(
                [compute_delta(t, REF_DATE) for t in dataset["t"].values]
            )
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
                    t=dataset.where(dataset["SCL"] != 0)["t"]
                )  # remove no data
                dataset = dataset[load_variable]
                sits = torch.Tensor(dataset.astype("int16").to_array().values)
            else:
                dataset = dataset[load_variable]
                sits = torch.Tensor(dataset.to_array().values)
            return OneMod(sits=sits, doy=time)
    except (rasterio.errors.RasterioIOError, ValueError) as err:
        my_logger.debug(f"error {err}")
        return None
