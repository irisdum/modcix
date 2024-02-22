from dataclasses import dataclass

from einops import rearrange
from openeo_mmdc.dataset.dataclass import ItemTensorMMDC, MaskMod, PaddingMMDC
from openeo_mmdc.dataset.padding import apply_padding
from torch import Tensor


@dataclass
class PrestoOneMod:
    sits: Tensor
    doy: Tensor
    latlons: Tensor
    mask: MaskMod = MaskMod()
    latlons: Tensor|None=None
    true_doy: None | Tensor = None

    def apply_padding(self, max_len: int, allow_padd=True):
        if self.sits is not None:
            sits = rearrange(self.sits, "c t h w -> t c h w")
            t = sits.shape[0]
            sits, doy, padd_index = apply_padding(allow_padd, max_len, t, sits,
                                                  self.doy)
            # print(doy.shape)
            if self.true_doy is not None:
                raise NotImplementedError
            if self.mask.mask_cld is not None:
                raise NotImplementedError
            return PrestoOneMod(
                sits=sits,
                doy=doy,
                mask=MaskMod(padd_mask=padd_index),
                latlons=self.latlons,
            )

        return None


@dataclass
class ItemTensorMMDCPresto:
    s2: PrestoOneMod | None = None
    s1_asc: PrestoOneMod | None = None
    s1_desc: PrestoOneMod | None = None
    dem: PrestoOneMod | None = None
    agera5: PrestoOneMod | None = None

    def apply_padding(self, paddmmdc: PaddingMMDC):
        return ItemTensorMMDC(
            self.s2.apply_padding(paddmmdc.max_len_s2),
            s1_asc=self.s1_asc.apply_padding(paddmmdc.max_len_s1_asc),
            s1_desc=self.s1_desc.apply_padding(paddmmdc.max_len_s1_desc),
            dem=self.dem,
            agera5=self.agera5.apply_padding(paddmmdc.max_len_agera5),
        )


@dataclass
class CDInput:
    year1: ItemTensorMMDC | ItemTensorMMDCPresto
    year2: ItemTensorMMDC | ItemTensorMMDCPresto
    raster: Tensor
    mask_raster: Tensor | None = None

    def apply_padding(self, paddmmdc: PaddingMMDC):
        return CDInput(
            year1=self.year1.apply_padding(paddmmdc),
            year2=self.year2.apply_padding(paddmmdc),
            raster=self.raster,
        )
