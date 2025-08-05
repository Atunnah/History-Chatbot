from __future__ import annotations

import tempfile
import time
from pathlib import Path

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter
from docling.document_converter import PdfFormatOption
from docling.document_converter import WordFormatOption
from docling.pipeline.simple_pipeline import SimplePipeline
from docling_core.types.doc import ImageRefMode
from shared.base import BaseModel
from shared.base import BaseService
from shared.logging.logger import get_logger
from shared.settings.models import ConverterSettings

logger = get_logger(__name__)


class DocumentsLoaderInput(BaseModel):
    path: str


class DocumentsLoaderOutput(BaseModel):
    text: str
    conv_res: object
    md_embedded: str
    md_referenced: str


class DocumentsLoaderService(BaseService):
    """
    DocsLoader encapsulates document conversion functionality.
    It converts a document (PDF or DOCX) to markdown files with embedded or referenced images.
    """

    settings: ConverterSettings

    @property
    def _get_converter(self):
        pipeline_options = PdfPipelineOptions(
            images_scale=self.settings.images_scale,
            generate_page_images=self.settings.generate_page_images,
            generate_picture_images=self.settings.generate_picture_images,
            do_code_enrichment=self.settings.do_code_enrichment,
        )
        return DocumentConverter(
            allowed_formats=[
                InputFormat.PDF,
                InputFormat.DOCX,
                InputFormat.HTML,
                InputFormat.IMAGE,
                InputFormat.PPTX,
                InputFormat.ASCIIDOC,
                InputFormat.CSV,
                InputFormat.MD,
            ],
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options),
                InputFormat.DOCX: WordFormatOption(pipeline_cls=SimplePipeline),
            },
        )

    async def process(self, inputs: DocumentsLoaderInput) -> DocumentsLoaderOutput:
        """
        Convert a document (PDF or DOCX) to Markdown with embedded and referenced images.
        """
        input_doc_path = Path(inputs.path)

        if not input_doc_path.exists():
            logger.error(
                'Input document not found',
                extra={'file_path': inputs.path},
            )
            raise FileNotFoundError(f'Input document not found: {inputs.path}')

        logger.info(
            'Starting document conversion',
            extra={'file_path': str(input_doc_path)},
        )

        start_time = time.time()

        # Convert the document using the configured converter
        conv_res = self._get_converter.convert(input_doc_path)
        doc_filename = conv_res.input.file.stem

        with tempfile.TemporaryDirectory() as tmp:
            temp_path = Path(tmp)

            md_embedded = temp_path / f'{doc_filename}-with-images.md'
            md_referenced = temp_path / f'{doc_filename}-with-image-refs.md'

            # Save in Markdown with embedded images
            logger.info(
                'Saving markdown with embedded images',
                extra={'output_path': str(md_embedded)},
            )
            conv_res.document.save_as_markdown(
                md_embedded, image_mode=ImageRefMode.EMBEDDED,
            )

            # Save in Markdown with referenced images
            logger.info(
                'Saving markdown with referenced images',
                extra={'output_path': str(md_referenced)},
            )
            conv_res.document.save_as_markdown(
                md_referenced, image_mode=ImageRefMode.REFERENCED,
            )

            # Export to plain Markdown text
            text = conv_res.document.export_to_markdown(image_placeholder='')

            elapsed = time.time() - start_time
            logger.info(
                'Document converted successfully',
                extra={
                    'file_path': str(input_doc_path),
                    'elapsed_seconds': round(elapsed, 2),
                    'embedded_md': str(md_embedded),
                    'referenced_md': str(md_referenced),
                },
            )

        return DocumentsLoaderOutput(
            text=text,
            conv_res=conv_res,
            md_embedded=str(md_embedded),
            md_referenced=str(md_referenced),
        )
