from __future__ import annotations

from fastapi import APIRouter
from fastapi import Form
from fastapi import status
from fastapi.encoders import jsonable_encoder
from pydantic import EmailStr
from api.helpers.exception_handler import ExceptionHandler
from api.helpers.exception_handler import ResponseMessage
from services.log_in import LogInInput
from services.log_in import LogInService
from shared.logging import get_logger
from shared.utils import get_settings

settings = get_settings()

log_in_endpoint = APIRouter(prefix='/v1')

logger = get_logger(__name__)


@log_in_endpoint.post(
    '/log_in',
    response_model=None,
    responses={
        status.HTTP_200_OK: {
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.SUCCESS,
                        'info': {
                            'access_token': 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
                            'token_type': 'Bearer',
                            'expires_in': 3600
                        },
                    },
                },
            },
        },
        status.HTTP_400_BAD_REQUEST: {
            'description': 'Bad Request - Invalid credentials',
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.BAD_REQUEST,
                    },
                },
            },
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            'description': 'Internal Server Error - Error during login',
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.INTERNAL_SERVER_ERROR,
                    },
                },
            },
        },
    },
)
async def log_in(
    email: EmailStr = Form(...),
    password: str = Form(...),
):
    exception_handler = ExceptionHandler(
        logger=logger.bind(), service_name=__name__,
    )

    login_input = LogInInput(
        email=email,
        password=password,
    )
    
    try:
        login_service = LogInService(settings=settings)
        result = login_service.process(login_input)
        return exception_handler.handle_success(jsonable_encoder(result))
    except ValueError as e:
        return exception_handler.handle_bad_request(
            message=str(e),
            extra={'email': email},
        )
    except Exception as e:
        logger.error(f'Error while processing login request: {e}')
        return exception_handler.handle_exception(
            e=f'Error while processing login request: {e}',
            extra={'email': email},
        )
    