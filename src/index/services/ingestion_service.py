from __future__ import annotations

from pathlib import Path

from docling.chunking import HybridChunker
from adapters.loader.documents_loader import DocumentsLoaderInput
from adapters.loader.documents_loader import DocumentsLoaderService
from adapters.qdrant.qdrant import QdrantModel
from shared.base import BaseModel
from shared.base import BaseService
from shared.logging.logger import get_logger
from shared.minio.minio_client import MinioClient
from shared.minio.minio_client import MinIOInput
from shared.settings import Settings

logger = get_logger(__name__)


class DocumentIngestionInput(BaseModel):
    file_path: str


class DocumentIngestionOutput(BaseModel):
    status: bool


class DocumentIngestionService(BaseService):
    """
    Coordinates the process of ingesting documents into the vector store (Qdrant).
    """

    settings: Settings

    @property
    def minio_client(self) -> MinioClient:
        return MinioClient(settings=self.settings.minio)

    @property
    def loader(self) -> DocumentsLoaderService:
        return DocumentsLoaderService(settings=self.settings.converter)

    @property
    def chunker(self) -> HybridChunker:
        return HybridChunker(
            max_tokens=self.settings.chunker.max_tokens,
            tokenizer=self.settings.chunker.tokenizer,
        )

    @property
    def qdrant_model(self) -> QdrantModel:
        return QdrantModel(settings=self.settings)

    async def process(self, inputs: DocumentIngestionInput) -> DocumentIngestionOutput:
        logger.info(
            'Starting document ingestion',
            extra={'file_path': inputs.file_path},
        )

        if not inputs.file_path or not Path(inputs.file_path).exists():
            logger.error(
                'File not found',
                extra={'file_path': inputs.file_path},
            )
            return DocumentIngestionOutput(status=False)

        try:
            file_name = Path(inputs.file_path).name
            bucket_name = self.settings.minio.bucket

            # Ensure bucket exists
            logger.info(
                'Ensuring MinIO bucket exists',
                extra={'bucket': bucket_name},
            )
            self.minio_client.make_bucket_if_not_exists(bucket_name)

            # Upload to MinIO
            logger.info(
                'Uploading file to MinIO',
                extra={
                    'bucket': bucket_name,
                    'file_path': inputs.file_path,
                    'object_name': file_name,
                },
            )
            upload_future = self.minio_client.put_object(
                MinIOInput(
                    bucket_name=bucket_name,
                    object_name=file_name,
                    file_path=inputs.file_path,
                ),
            )
            try:
                upload_future.result()
                logger.info(
                    'Upload successful',
                    extra={
                        'file_name': file_name,
                        'bucket': bucket_name,
                    },
                )
            except Exception as upload_error:
                logger.error(
                    'Upload to MinIO failed',
                    extra={
                        'error': str(upload_error),
                        'file_path': inputs.file_path,
                    },
                )
                return DocumentIngestionOutput(status=False)

            # Convert document
            logger.info(
                'Converting document',
                extra={'file_path': inputs.file_path},
            )
            converted = await self.loader.process(
                DocumentsLoaderInput(path=inputs.file_path),
            )

            conv_res = converted.conv_res
            doc_chunks = list(self.chunker.chunk(conv_res.document))

            logger.info(
                'Chunking completed',
                extra={
                    'file_path': inputs.file_path,
                    'num_chunks': len(doc_chunks),
                },
            )

            if not doc_chunks:
                logger.warning(
                    'No chunks generated',
                    extra={'file_path': inputs.file_path},
                )
                return DocumentIngestionOutput(status=False)

            self.qdrant_model.seed(data=doc_chunks)

            logger.info(
                'Document successfully ingested into Qdrant',
                extra={'file_path': inputs.file_path},
            )

        except Exception as e:
            logger.exception(
                'Unexpected ingestion failure',
                extra={
                    'file_path': inputs.file_path,
                    'error': str(e),
                },
            )
            return DocumentIngestionOutput(status=False)

        return DocumentIngestionOutput(status=True)
