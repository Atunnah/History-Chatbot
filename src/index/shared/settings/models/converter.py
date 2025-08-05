from __future__ import annotations

from shared.base import BaseModel


class ConverterSettings(BaseModel):
    images_scale: float
    generate_page_images: bool
    generate_picture_images: bool
    do_code_enrichment: bool
