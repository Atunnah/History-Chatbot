from __future__ import annotations

from typing import cast

from api.helpers import LoggingMiddleware
from api.routers import upload
from asgi_correlation_id import CorrelationIdMiddleware
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from shared.logging import get_logger
from shared.logging import setup_logging

setup_logging(json_logs=False)
logger = get_logger('api')

app = FastAPI(title='Index API - CHATBOT CONQUER ALL', version='1.0.0')


# add middleware to generate correlation id
app.add_middleware(LoggingMiddleware, logger=logger)
app.add_middleware(CorrelationIdMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

# app.include_router(
#     upload_endpoint,
# )

@app.get('/docs', include_in_schema=False)
async def custom_swagger_ui_html():
    """Custom Swagger UI docs endpoint"""
    return get_swagger_ui_html(
        openapi_url=cast(str, app.openapi_url),
        title=f'{app.title} - API Documentation',
        swagger_js_url='https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js',
        swagger_css_url='https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css',
    )


# Health check endpoint
@app.get('/', tags=['health'])
async def root():
    """Root endpoint for health checks"""
    return {
        # "name": get_settings().APP_NAME,
        'version': app.version,
        'status': 'healthy',
    }


app.include_router(
    upload.upload_endpoint,
    prefix='/v1/chat',
    tags=['upload'],
)

if __name__ == '__main__':
    import uvicorn
    uvicorn.run('main:app', host='0.0.0.0', port=8000)
