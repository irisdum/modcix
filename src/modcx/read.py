import logging
from pathlib import Path
from typing import Literal

import rasterio
import torch
from einops import repeat
from openeo_mmdc.dataset.dataclass import ItemTensorMMDC, MaskMod, OneMod
from pastis_eo.constant import REF_DATE, S1_BANDS, S2_BANDS
from pastis_eo.time import compute_delta
from pyproj import Transformer
from rioxarray import rioxarray

from modcx.dataclass import PrestoOneMod
from modcx.utils import spatial_split_sits

my_logger = logging.getLogger(__name__)


def prepare_input_one_year(
    s2_path, s1_path, geometry, monthly: bool = False
) -> list[ItemTensorMMDC] | None:
    """

    Parameters
    ----------
    s2_path :
    s1_path :
    geometry :
    monthly :

    Returns
    -------

    """
    if s2_path is not None:
        if not monthly:
            s2_item = open_netcdf_pastis(
                s2_path, geometry=geometry, load_variable=S2_BANDS, mod="s2"
            )
        else:
            s2_item = open_netcdf_pastis_month(
                s2_path, geometry=geometry, load_variable=S2_BANDS, mod="s2"
            )
    else:
        s2_item = [None] * 4
    if s1_path is not None:
        if not monthly:
            s1_item = open_netcdf_pastis(
                s1_path, geometry=geometry, load_variable=S1_BANDS, mod="s1"
            )
        else:
            raise NotImplementedError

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
) -> list[OneMod] | None:
    """

    Parameters
    ----------
    path_netcdf : path to a netcdf
    geometry : a geojson geometry
    load_variable : list of the bands to save. Determine also the orders of the bands in the output SITS
    mod : the modality either sentinel 2 or Sentinel 2
    max_cc : maximum cloud cover in the saved patch
    split_value : split the input netcdf into tensor of spatial dimension split_value

    Returns
    -------
    If no issues with opening the data return a list of OneMod
    """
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
                dataset = dataset.rio.clip(
                    [geometry]
                )  # https://corteva.github.io/rioxarray/html/examples/clip_geom.html#Clip-using-a-geometry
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
                cld_mask = torch.Tensor(dataset[["CLM"]].to_array().values)
                mask_sits = MaskMod(
                    mask_cld=cld_mask.to(torch.int16),
                    mask_nan=None,
                    mask_slc=torch.Tensor(
                        dataset[["SCL"]].to_array().values
                    ).to(torch.int16),
                )
                dataset = dataset[load_variable]
                sits = torch.Tensor(dataset.astype("int16").to_array().values)
            else:
                dataset = dataset[load_variable]
                sits = torch.Tensor(dataset.to_array().values)

                mask_sits = MaskMod(None, None, None)

            assert sits.shape[-1] % split_value == 0
            time = torch.Tensor(
                [compute_delta(t, REF_DATE) for t in dataset["t"].values]
            )
            tuple_sits = spatial_split_sits(sits, crop_size=split_value)
            if mask_sits.mask_cld is not None:
                tuple_cld_mask = spatial_split_sits(
                    mask_sits.mask_cld, crop_size=split_value
                )
            else:
                tuple_cld_mask = [None] * len(tuple_sits)
            if mask_sits.mask_slc is not None:
                tuple_slc_mask = spatial_split_sits(
                    mask_sits.mask_slc, crop_size=split_value
                )
            else:
                tuple_slc_mask = [None] * len(tuple_sits)
            return [
                OneMod(
                    sits=tuple_sits[i],
                    doy=time,
                    mask=MaskMod(
                        mask_cld=tuple_cld_mask[i], mask_slc=tuple_slc_mask[i]
                    ),
                )
                for i in range(len(tuple_sits))
            ]
    except (rasterio.errors.RasterioIOError, ValueError) as err:
        my_logger.debug(f"error {err}")
        return None


def open_netcdf_pastis_month(
    path_netcdf: str | Path,
    geometry,
    load_variable=None,
    mod: Literal["s2", "s1"] = "s2",
    max_cc: None | float = 1,
    split_value: int = 64,
) -> list[PrestoOneMod]:
    """
    PROBABLY OBSOLETE
    Parameters
    ----------
    path_netcdf : path to file which is opened
    geometry :  a geojson geometry
    load_variable : list of the bands to save. Determine also the orders of the bands in the output SITS
    mod : sentinel 2 or sentinel 1
    max_cc : unused parameters
    split_value : the output path size

    Returns
    -------

    """
    try:
        with rioxarray.open_rasterio(
            path_netcdf,
            chunks="auto",
            parallel=False,
            mask_and_scale=False,
            decode_times=True,
        ) as dataset:
            # my_logger.info(f"path {path_netcdf} \n geo {geometry}")
            # my_logger.info(f"indic {geometry.geometry.crs}")
            if geometry is not None:
                dataset = dataset.rio.clip([geometry])
            if mod == "s2":
                dataset = dataset.where(dataset["CLM"] != 1)
                my_logger.debug(dataset)
                dataset = dataset.resample(t="1M").median(dim="t")
                dataset = dataset[load_variable]
                sits = torch.Tensor(dataset.astype("int16").to_array().values)
                time = [
                    compute_delta(t, REF_DATE) for t in dataset["t"].values
                ]
                transformer_latlon = Transformer.from_crs(
                    dataset.crs.crs_wkt, "EPSG:4326", always_xy=True
                )
                lon, lat = transformer_latlon.transform(dataset.x, dataset.y)
                # print(lon.shape)
                lat = torch.Tensor(
                    repeat(
                        lat[:, None],
                        "h w -> h (repeat w)",
                        repeat=lon.shape[0],
                    )
                )
                lon = torch.Tensor(
                    repeat(
                        lon[None, :],
                        "h w -> (repeat h)  w",
                        repeat=lat.shape[0],
                    )
                )
                # print(lat.shape,lon.shape)
                latlons = torch.stack([lat, lon], dim=0)
                tuple_latlons = spatial_split_sits(
                    latlons, crop_size=split_value
                )
                tuple_sits = spatial_split_sits(sits, crop_size=split_value)
                return [
                    PrestoOneMod(
                        sits=tuple_sits[i], doy=time, latlons=tuple_latlons[i]
                    )
                    for i in range(len(tuple_sits))
                ]

            else:
                raise NotImplementedError
    except (rasterio.errors.RasterioIOError, ValueError) as err:
        my_logger.debug(f"error {err}")

        return None
