from __future__ import annotations

from api.helpers import StreamAgentService
from api.helpers.exception_handler import ExceptionHandler
from api.helpers.exception_handler import ResponseMessage
from fastapi import APIRouter
from fastapi import Body
from fastapi import status
from shared.logging import get_logger
from shared.utils import get_settings
from sse_starlette.sse import EventSourceResponse

from ..models.agent import StreamAgentInput

logger = get_logger(__name__)
# Initialize settings
settings = get_settings()

router = APIRouter()

try:
    # Create a global instance of StreamAgentService
    stream_agent_service = StreamAgentService(
        settings=settings,
    )
    logger.info('StreamAgentService initialized successfully')
except Exception as e:
    logger.error(f'Failed to initialize StreamAgentService: {e}')
    stream_agent_service = None


@router.post(
    '/invoke-stream',
    response_model=None,
    responses={
        status.HTTP_200_OK: {
            'content': {
                'application/json': {
                    'example': {
                        'message': ResponseMessage.SUCCESS,
                        'info': {
                            'chunks': [
                                {
                                    'content': 'T', 'args': {}, 'name': 'agent',
                                    'id': 'run-8835a4dd-a913-4ece-8bc2-32f72bb91371', 'finishReason': None,
                                },
                                {
                                    'content': 'ôi', 'args': {}, 'name': 'agent',
                                    'id': 'run-8835a4dd-a913-4ece-8bc2-32f72bb91371', 'finishReason': None,
                                },
                            ],
                        },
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
async def invoke_agent_streamed(
    request_body: StreamAgentInput = Body(...),
) -> EventSourceResponse:
    """
    Invoke the agent service with streaming response.
    """
    exception_handler = ExceptionHandler(
        logger=logger.bind(), service_name=__name__,
    )

    user_id = request_body.user_id
    conversation_id = request_body.conversation_id
    query = request_body.query

    # Validate input using exception_handler
    if not user_id:
        return exception_handler.handle_bad_request(
            message='user_id is required',
            extra={'field': 'user_id'},
        )

    if not query:
        return exception_handler.handle_bad_request(
            message='query is required',
            extra={'field': 'query'},
        )

    if not query.strip():
        return exception_handler.handle_bad_request(
            message='query cannot be empty',
            extra={'field': 'query'},
        )

    try:
        stream_agent_input = StreamAgentInput(
            user_id=user_id,
            conversation_id=conversation_id,
            query=query,
        )
        return EventSourceResponse(stream_agent_service.process(stream_agent_input))
    except Exception as e:
        logger.error(f'Error creating EventSourceResponse: {e}', exc_info=True)
        return exception_handler.handle_exception(
            e='Failed to create streaming response',
            extra={
                'user_id': user_id,
                'conversation_id': conversation_id, 'error': str(e),
            },
        )
