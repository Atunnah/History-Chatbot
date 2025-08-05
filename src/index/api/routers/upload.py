from __future__ import annotations

import os
import uuid
from pathlib import Path

from api.helpers.exception_handler import ExceptionHandler
from api.helpers.exception_handler import ResponseMessage
from services.ingestion_service import DocumentIngestionInput
from services.ingestion_service import DocumentIngestionService
from fastapi import APIRouter
from fastapi import File
from fastapi import status
from fastapi import UploadFile
from shared.logging import get_logger
from shared.utils import get_settings

logger = get_logger(__name__)
upload_endpoint = APIRouter(prefix='/v1')
settings = get_settings()

UPLOAD_DIR = Path('D:/tmp/uploads')
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@upload_endpoint.post(
    '/upload',
    responses={
        status.HTTP_200_OK: {
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.SUCCESS,
                        'info': {'status': True},
                    },
                },
            },
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            'description': 'Internal Server Error',
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.INTERNAL_SERVER_ERROR,
                    },
                },
            },
        },
        status.HTTP_400_BAD_REQUEST: {
            'description': 'Bad Request',
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.BAD_REQUEST,
                    },
                },
            },
        },
        status.HTTP_422_UNPROCESSABLE_ENTITY: {
            'description': 'Unsupported File Format',
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.UNPROCESSABLE_ENTITY,
                    },
                },
            },
        },
    },
)
async def upload_file(file: UploadFile = File(...)):
    exception_handler = ExceptionHandler(
        logger=logger.bind(), service_name=__name__,
    )

    # Read and save file locally
    try:
        file_suffix = Path(file.filename).suffix
        if not file_suffix:
            return exception_handler.handle_unprocessable_entity(
                message='Uploaded file has no extension',
                extra={'file_name': file.filename},
            )

        local_filename = f'{uuid.uuid4()}{file_suffix}'
        local_file_path = UPLOAD_DIR / local_filename

        contents = await file.read()
        with local_file_path.open('wb') as buffer:
            buffer.write(contents)

        logger.info(
            'File saved locally', extra={
                'file_path': str(local_file_path),
            },
        )

    except Exception as e:
        return exception_handler.handle_bad_request(
            message=f'Failed to save uploaded file: {e}',
            extra={'file_name': file.filename},
        )

    # Initialize services
    try:
        ingestion_service = DocumentIngestionService(settings=settings)
    except Exception as e:
        return exception_handler.handle_exception(
            e=f'Failed to initialize services: {e}',
            extra={'file_name': file.filename},
        )

    # Ingest into Qdrant
    try:
        ingestion_input = DocumentIngestionInput(
            file_path=str(local_file_path),
        )
        result = await ingestion_service.process(ingestion_input)

        if not result.status:
            return exception_handler.handle_bad_request(
                message='Document ingestion failed (result.status=False)',
                extra={'file_path': str(local_file_path)},
            )

    except Exception as e:
        return exception_handler.handle_exception(
            e=f'Failed to ingest document: {e}',
            extra={'file_path': str(local_file_path)},
        )

    # Clean up
    try:
        os.remove(local_file_path)
        logger.info(
            'Local file removed', extra={
                'file_path': str(local_file_path),
            },
        )
    except Exception as cleanup_error:
        logger.warning(f'Failed to remove local file: {cleanup_error}')

    return exception_handler.handle_success_status
