from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from uuid import uuid4

from dotenv import find_dotenv
from dotenv import load_dotenv
from src.query.shared.postgre import SQLDatabase as Database
from src.query.shared.postgre.database.controller.user_controller import UserController
from src.query.shared.postgre.database.schemas import User

# Đảm bảo load biến môi trường từ file .env nếu có
sys.path.append(str(Path(__file__).parent.parent.parent.parent))
load_dotenv(find_dotenv())


class TestSQLDatabase(unittest.TestCase):
    def setUp(self) -> None:
        self.database = Database(
            host=os.environ.get('POSTGRES__HOST', 'localhost'),
            port=int(os.environ.get('POSTGRES__PORT', '15432')),
            db=os.environ.get('POSTGRES__DB', 'Chatbot-Conquer-All'),
            username=os.environ.get('POSTGRES__USERNAME', 'postgres'),
            password=os.environ.get('POSTGRES__PASSWORD', 'postgres'),
        )
        self.repo = UserController()

    def test_user_crud(self):
        data = {
            'id': uuid4().hex,
            'name': 'Test User',
            'username': 'test',
            'password': 'testpass',
            'role': 'admin',
            'email': 'test@example.com',
        }
        new_data = {
            'name': 'Test User 1',
            'username': 'test1',
            'password': 'testpass1',
            'role': 'user',
            'email': 'test1@example.com',
        }
        datamodel = User(**data)
        with self.database.sessionmaker() as session:
            obj = self.repo.insert(session, datamodel)
            self.assertIsNotNone(obj.id)
            self.assertIsNotNone(obj.created_at)
        with self.database.sessionmaker() as session:
            if not obj.id:
                self.skipTest('User not found')
            queried_obj = self.repo.get_by_id(session, obj.id)
            self.assertIsNotNone(queried_obj)
            for k, v in obj.model_dump().items():
                self.assertEqual(getattr(queried_obj, k), v)
        with self.database.sessionmaker() as session:
            updated_obj = self.repo.update(
                session,
                User(**new_data, id=obj.id),
            )
            self.assertIsNotNone(updated_obj)
            if not updated_obj:
                self.fail('User not found')
            self.assertNotEqual(updated_obj.updated_at, obj.updated_at)
            for k, v in new_data.items():
                self.assertEqual(getattr(updated_obj, k), v)
        # with self.database.sessionmaker() as session:
        #     deleted_obj = self.repo.delete(session, obj.id)
        #     self.assertIsNotNone(deleted_obj)
        #     if not deleted_obj:
        #         self.fail('User not found')
        #     self.assertEqual(deleted_obj.id, obj.id)
        #     self.assertIsNotNone(deleted_obj.updated_at)
        #     if not deleted_obj.id:
        #         self.fail('User not found')
        #     self.assertIsNone(self.repo.get_by_id(session, deleted_obj.id))


if __name__ == '__main__':
    unittest.main()


# python -m unittest discover -s app/test -p "*.py"
