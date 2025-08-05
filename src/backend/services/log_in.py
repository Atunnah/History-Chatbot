from __future__ import annotations

import bcrypt
import jwt
from datetime import datetime, timedelta, timezone
from shared.base import BaseModel
from shared.base import BaseService
from shared.logging import get_logger
from shared.postgre.database.sql_database import SQLDatabase as Database
from shared.settings import Settings

logger = get_logger(__name__)


class LogInInput(BaseModel):
    email: str
    password: str


class LogInOutput(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    message: str
    user_id: str


class LogInService(BaseService):
    settings: Settings

    @property
    def _db(self):
        return Database(
            host=self.settings.postgres.host,
            db=self.settings.postgres.db,
            username=self.settings.postgres.username,
            password=self.settings.postgres.password,
            port=self.settings.postgres.port,
        )

    def process(self, inputs: LogInInput) -> LogInOutput:
        try:
            database = self._db
            with database.get_session() as session:
                users = database.get_user(session, filter={'email': inputs.email})
                if not users:
                    raise ValueError('Invalid email or password')

                user = users[0]

                if not bcrypt.checkpw(inputs.password.encode('utf-8'), user.password.encode('utf-8')):
                    raise ValueError('Invalid email or password')

                token_payload = {
                    'sub': str(user.id),
                    'email': user.email,
                    'exp': datetime.now(timezone.utc) + timedelta(seconds=self.settings.jwt.expires_in),
                    'iat': datetime.now(timezone.utc),
                }
                token = jwt.encode(token_payload, self.settings.jwt.secret_key, algorithm=self.settings.jwt.algorithm)

                logger.info(
                    'User logged in successfully',
                    extra={
                        'email': user.email,
                        'user_id': str(user.id),
                    },
                )

                return LogInOutput(
                    access_token=token,
                    token_type='Bearer',
                    expires_in=self.settings.jwt.expires_in,
                    message='Notification: Log in successfully!',
                    user_id=str(user.id),
                )

        except ValueError as ve:
            logger.warning(
                'Login failed due to invalid credentials',
                extra={'email': inputs.email},
            )
            raise ve

        except Exception as login_error:
            logger.error(
                'Error while processing login request',
                extra={
                    'error': str(login_error),
                    'email': inputs.email,
                },
            )
            raise login_error
