from __future__ import annotations

import re

from api.helpers.exception_handler import ExceptionHandler
from api.helpers.exception_handler import ResponseMessage
from services.sign_up import SignUpInput
from services.sign_up import SignUpService
from fastapi import APIRouter
from fastapi import Form
from fastapi import status
from fastapi.encoders import jsonable_encoder
from pydantic import EmailStr
from shared.logging import get_logger
from shared.postgre.database.sql_database import SQLDatabase as Database
from shared.utils import get_settings

settings = get_settings()

sign_up_endpoint = APIRouter(prefix='/v1')

logger = get_logger(__name__)


@sign_up_endpoint.post(
    '/sign_up',
    response_model=None,
    responses={
        status.HTTP_200_OK: {
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.SUCCESS,
                        'info': {},
                    },
                },
            },
        },
        status.HTTP_400_BAD_REQUEST: {
            'description': 'Bad Request - message is required',
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.BAD_REQUEST,
                    },
                },
            },
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            'description': 'Internal Server Error - Error during init conversation',
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.INTERNAL_SERVER_ERROR,
                    },
                },
            },
        },
        status.HTTP_422_UNPROCESSABLE_ENTITY: {
            'description': 'Unprocessable Entity - Format is not supported',
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.UNPROCESSABLE_ENTITY,
                    },
                },
            },
        },
        status.HTTP_404_NOT_FOUND: {
            'description': 'Destination Not Found',
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.NOT_FOUND,
                    },
                },
            },
        },
    },
)
async def sign_up(
    name: str = Form(...),
    user_name: str = Form(...),
    password: str = Form(...),
    email: EmailStr = Form(...),
    role: str = Form(...),
):
    try:
        db = Database(
            host=settings.postgres.host,
            db=settings.postgres.db,
            username=settings.postgres.username,
            password=settings.postgres.password,
            port=settings.postgres.port,
        )
    except Exception as e:
        logger.error(f'Database connection error: {e}')
        return ExceptionHandler(logger=logger.bind(), service_name=__name__).handle_exception(
            e=f'Database connection error: {e}',
            extra={},
        )

    exception_handler = ExceptionHandler(
        logger=logger.bind(), service_name=__name__,
    )
    if not re.match(r'^[a-zA-Z0-9_]+$', user_name):
        return exception_handler.handle_bad_request(
            message='Invalid username format. Only alphanumeric characters and underscores are allowed.',
            extra={'field': 'user_name'},
        )

    try:
        with db.sessionmaker() as session:
            existing_email_users = db.get_user(
                session, filter={'email': email},
            )
            if existing_email_users is not None and len(existing_email_users) > 0:
                return exception_handler.handle_bad_request(
                    message='Email already exists!',
                    extra={'field': 'email'},
                )
            existing_user_name = db.get_user(
                session, filter={'username': user_name},
            )
            if existing_user_name is not None and len(existing_user_name) > 0:
                return exception_handler.handle_bad_request(
                    message='User_name already exists!',
                    extra={'field': 'User_name'},
                )
    except Exception as e:
        return exception_handler.handle_exception(
            e=f'Error while checking duplicates in the database: {e}',
            extra={},
        )

    signup_input = SignUpInput(
        name=name,
        username=user_name,
        password=password,
        role=role,
        email=email,
    )
    try:
        signup_service = SignUpService(postges_settings=settings.postgres)
        result = signup_service.process(signup_input)
        return exception_handler.handle_success(jsonable_encoder(result))
    except Exception as e:
        logger.error(f'Error while processing the request: {e}')
        return exception_handler.handle_exception(
            e=f'Error while processing the request: {e}',
            extra={}, 
        )
    