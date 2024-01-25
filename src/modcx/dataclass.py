from dataclasses import dataclass

from openeo_mmdc.dataset.dataclass import ItemTensorMMDC
from torch import Tensor


@dataclass
class CDInput:
    year1: ItemTensorMMDC
    year2: ItemTensorMMDC
    raster: Tensor
