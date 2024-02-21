from dataclasses import dataclass


from openeo_mmdc.dataset.dataclass import ItemTensorMMDC,PaddingMMDC,MaskMod
from torch import Tensor


@dataclass
class CDInput:
    year1: ItemTensorMMDC
    year2: ItemTensorMMDC
    raster: Tensor
    mask_raster:Tensor|None=None
    def apply_padding(self,paddmmdc:PaddingMMDC):
        return CDInput(year1=self.year1.apply_padding(paddmmdc),year2=self.year2.apply_padding(paddmmdc),raster=self.raster)

@dataclass
class PrestoOneMod:
    sits: Tensor
    doy: Tensor
    mask: MaskMod = MaskMod()
    true_doy: None | Tensor = None
    lat:Tensor|None=None
    lon:Tensor|None=None
    def apply_padding(self, max_len: int, allow_padd=True):
        if self.sits is not None:
            sits = rearrange(self.sits, "c t h w -> t c h w")
            t = sits.shape[0]
            sits, doy, padd_index = apply_padding(
                allow_padd, max_len, t, sits, self.doy
            )
            #print(doy.shape)
            if self.true_doy is not None:
                raise NotImplementedError
            if self.mask.mask_cld is not None:
                raise NotImplementedError
            return PrestoOneMod(sits=sits, doy=doy, mask=MaskMod(padd_mask=padd_index),lat=self.lat,lon=self.lon)
        else:
            return None
