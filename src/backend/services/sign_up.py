from __future__ import annotations

import bcrypt 

from shared.base import BaseModel
from shared.base import BaseService
from shared.logging import get_logger
from shared.postgre.database.schemas import User
from shared.postgre.database.sql_database import SQLDatabase as Database
from shared.settings.settings import PostgresSettings


logger = get_logger(__name__)


class SignUpInput(BaseModel):
    name: str
    username: str
    password: str
    role: str
    email: str


class SignUpOutput(BaseModel):
    status: bool
    message: str | None = None


class SignUpService(BaseService):
    postges_settings: PostgresSettings

    @property
    def _db(self):
        return Database(
            host=self.postges_settings.host,
            db=self.postges_settings.db,
            username=self.postges_settings.username,
            password=self.postges_settings.password,
            port=self.postges_settings.port,
        )

    def process(self, inputs: SignUpInput) -> SignUpOutput:
        # Save to Postgres
        try:
            database = self._db
            with database.get_session() as session:
                hashed_password = bcrypt.hashpw(inputs.password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                # add user
                datamodel = User(
                    name=inputs.name,
                    username=inputs.username,
                    password=hashed_password,
                    role=inputs.role,
                    email=inputs.email,

                )
                database.insert_user(session, datamodel)
            logger.info(
                f'Added new user with user_name={inputs.username} to Postgres',
            )
        except Exception as e:
            logger.error(f'Failed to save user to Postgres: {e}')
            raise e
        return SignUpOutput(status=True, message='Registration successful')
    