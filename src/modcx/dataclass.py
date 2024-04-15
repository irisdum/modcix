from dataclasses import dataclass

from openeo_mmdc.dataset.dataclass import ItemTensorMMDC, PaddingMMDC
from torch import Tensor


@dataclass
class CDInput:
    year1: ItemTensorMMDC
    year2: ItemTensorMMDC
    raster: Tensor
    mask_raster: Tensor | None = None

    def apply_padding(self, paddmmdc: PaddingMMDC):
        return CDInput(
            year1=self.year1.apply_padding(paddmmdc),
            year2=self.year2.apply_padding(paddmmdc),
            raster=self.raster,
        )
