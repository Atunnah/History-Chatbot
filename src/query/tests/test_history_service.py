from __future__ import annotations

import os
import sys
import unittest
import uuid
from pathlib import Path
from uuid import uuid4

from domain.services.getting_history import GettingHistoryInput
from domain.services.getting_history import GettingHistoryService
from dotenv import find_dotenv
from dotenv import load_dotenv
from shared.postgre import SQLDatabase
from shared.postgre.database.controller.conversation_controller import ConversationController
from shared.postgre.database.controller.document_controller import DocumentController
from shared.postgre.database.controller.message_controller import MessageController
from shared.postgre.database.controller.user_controller import UserController
from shared.postgre.database.schemas import Conversation
from shared.postgre.database.schemas import Document
from shared.postgre.database.schemas import Message
from shared.postgre.database.schemas import User
from shared.settings.settings import Settings

# Add path to import modules
sys.path.append(str(Path(__file__).parent.parent.parent.parent))
load_dotenv(find_dotenv())


class TestDatabaseTables(unittest.TestCase):
    """Test cases for creating sample data in each database table"""

    def setUp(self) -> None:
        # Setup database
        self.database = SQLDatabase(
            host=os.environ.get('POSTGRES__HOST', 'localhost'),
            port=int(os.environ.get('POSTGRES__PORT', '15432')),
            db=os.environ.get('POSTGRES__DB', 'Chatbot-Conquer-All'),
            username=os.environ.get('POSTGRES__USERNAME', 'postgres'),
            password=os.environ.get('POSTGRES__PASSWORD', 'postgres'),
        )

        # Setup controllers
        self.user_controller = UserController()
        self.conversation_controller = ConversationController()
        self.message_controller = MessageController()
        self.document_controller = DocumentController()

        # Setup settings
        self.settings = Settings()

        # Generate test data
        self.conversation_id = uuid4().hex
        self.user_id = uuid4().hex

    def test_get_history_empty(self):
        """Test getting history for non-existent conversation"""
        # Create GettingHistoryService
        history_service = GettingHistoryService(
            settings=self.settings.postgres,
        )

        # Test with non-existent conversation ID
        input_data = GettingHistoryInput(
            conversation_id=uuid.UUID(
                '00000000-0000-0000-0000-000000000000',
            ),
        )
        result = history_service.process(input_data)

        self.assertEqual(result.history, [])

        # Test with None conversation ID
        input_data_none = GettingHistoryInput(conversation_id=None)
        result_none = history_service.process(input_data_none)

        self.assertEqual(result_none.history, [])

    def test_create_users(self):
        """Test creating sample users"""
        print('\n=== Testing User Creation ===')

        test_users = [
            {
                'id': uuid.uuid4(),
                'username': 'alice_smith',
                'password': 'hashed_password_123',
                'role': 'user',
                'email': 'alice@example.com',
            },
            {
                'id': uuid.uuid4(),
                'username': 'bob_jones',
                'password': 'hashed_password_456',
                'role': 'admin',
                'email': 'bob@example.com',
            },
            {
                'id': uuid.uuid4(),
                'username': 'charlie_brown',
                'password': 'hashed_password_789',
                'role': 'user',
                'email': 'charlie@example.com',
            },
        ]

        created_users = []

        try:
            with self.database.sessionmaker() as session:
                for user_data in test_users:
                    user = User(**user_data)
                    created_user = self.user_controller.insert(session, user)
                    created_users.append(created_user)

                    print(
                        f'✅ Created user: {created_user.username} ({created_user.role}) - {created_user.email}',
                    )

                    # Verify user was created
                    self.assertIsNotNone(created_user.id)
                    self.assertEqual(
                        created_user.username,
                        user_data['username'],
                    )
                    self.assertEqual(created_user.role, user_data['role'])
                    self.assertEqual(created_user.email, user_data['email'])

            print(f'📊 Total users created: {len(created_users)}')

        except Exception as e:
            self.fail(f'User creation test failed: {e}')

    def test_create_conversations(self):
        """Test creating sample conversations (requires users first)"""
        print('\n=== Testing Conversation Creation ===')

        # First create a user
        user_id = uuid.uuid4()
        user = User(
            id=user_id,
            username='test_user_for_conv',
            role='user',
            email='test@example.com',
        )

        test_conversations = [
            {
                'id': uuid.uuid4(),
                'user_id': user_id,
                'name_conver': 'AI Assistant Help',
                'status': 'active',
                'language': 'English',
            },
            {
                'id': uuid.uuid4(),
                'user_id': user_id,
                'name_conver': 'Project Discussion',
                'status': 'active',
                'language': 'Vietnamese',
            },
            {
                'id': uuid.uuid4(),
                'user_id': user_id,
                'name_conver': 'Technical Support',
                'status': 'closed',
                'language': 'English',
            },
        ]

        created_conversations = []

        try:
            with self.database.sessionmaker() as session:
                # Create user first
                created_user = self.user_controller.insert(session, user)
                print(
                    f'📝 Created user for conversations: {created_user.username}',
                )

                # Create conversations
                for conv_data in test_conversations:
                    conversation = Conversation(**conv_data)
                    created_conv = self.conversation_controller.insert(
                        session, conversation,
                    )
                    created_conversations.append(created_conv)

                    print(
                        f'✅ Created conversation: {created_conv.name_conver} (ID: {created_conv.id})',
                    )

                    # Verify conversation was created
                    self.assertIsNotNone(created_conv.id)
                    self.assertEqual(created_conv.user_id, user_id)
                    self.assertEqual(
                        created_conv.name_conver,
                        conv_data['name_conver'],
                    )

            print(
                f'📊 Total conversations created: {len(created_conversations)}',
            )

        except Exception as e:
            self.fail(f'Conversation creation test failed: {e}')

    def test_create_messages(self):
        """Test creating sample messages (requires user and conversation first)"""
        print('\n=== Testing Message Creation ===')

        # Create user and conversation first
        user_id = uuid.uuid4()
        conversation_id = uuid.uuid4()

        user = User(
            id=user_id,
            username='test_user_for_messages',
            role='user',
            email='messages@example.com',
        )

        conversation = Conversation(
            id=conversation_id,
            user_id=user_id,
            name_conver='Message Test Conversation',
            status='active',
            language='English',
        )

        test_messages = [
            {
                'id': uuid.uuid4(),
                'conversation_id': conversation_id,
                'type': 'user',
                'content': 'Hello! Can you help me with Python programming?',
            },
            {
                'id': uuid.uuid4(),
                'conversation_id': conversation_id,
                'type': 'assistant',
                'content': 'Of course! I\'d be happy to help you with Python. What specific topic would you like to learn about?',
            },
            {
                'id': uuid.uuid4(),
                'conversation_id': conversation_id,
                'type': 'user',
                'content': 'I need help with database connections using SQLAlchemy.',
            },
            {
                'id': uuid.uuid4(),
                'conversation_id': conversation_id,
                'type': 'assistant',
                'content': 'SQLAlchemy is a great choice! Here\'s how you can create a basic database connection...',
            },
        ]

        created_messages = []

        try:
            with self.database.sessionmaker() as session:
                # Create prerequisites
                created_user = self.user_controller.insert(session, user)
                created_conv = self.conversation_controller.insert(
                    session, conversation,
                )

                print(f'📝 Created user: {created_user.username}')
                print(f'📝 Created conversation: {created_conv.name_conver}')

                # Create messages
                for msg_data in test_messages:
                    message = Message(**msg_data)
                    created_msg = self.message_controller.insert(
                        session, message,
                    )
                    created_messages.append(created_msg)

                    print(
                        f'✅ Created message ({created_msg.type}): {created_msg.content[:50]}...',
                    )

                    # Verify message was created
                    self.assertIsNotNone(created_msg.id)
                    self.assertEqual(
                        created_msg.conversation_id, conversation_id,
                    )
                    self.assertEqual(created_msg.type, msg_data['type'])

            print(f'📊 Total messages created: {len(created_messages)}')

        except Exception as e:
            self.fail(f'Message creation test failed: {e}')

    def test_create_documents(self):
        """Test creating sample documents (requires user first)"""
        print('\n=== Testing Document Creation ===')

        # Create user first
        user_id = uuid.uuid4()
        user = User(
            id=user_id,
            username='test_user_for_docs',
            role='user',
            email='docs@example.com',
        )

        test_documents = [
            {
                'id': uuid.uuid4(),
                'user_id': user_id,
                'document_name': 'Python Tutorial.pdf',
                'version': 1,
                'link': 'https://example.com/docs/python-tutorial-v1.pdf',
            },
            {
                'id': uuid.uuid4(),
                'user_id': user_id,
                'document_name': 'API Documentation',
                'version': 2,
                'link': 'https://api.example.com/docs/v2',
            },
            {
                'id': uuid.uuid4(),
                'user_id': None,  # Public document
                'document_name': 'Public FAQ',
                'version': 1,
                'link': 'https://help.example.com/faq',
            },
        ]

        created_documents = []

        try:
            with self.database.sessionmaker() as session:
                # Create user first
                created_user = self.user_controller.insert(session, user)
                print(f'📝 Created user for documents: {created_user.username}')

                # Create documents
                for doc_data in test_documents:
                    document = Document(**doc_data)
                    created_doc = self.document_controller.insert(
                        session, document,
                    )
                    created_documents.append(created_doc)

                    owner = 'Public' if doc_data['user_id'] is None else f'User {user_id}'
                    print(
                        f'✅ Created document: {created_doc.document_name} (Owner: {owner})',
                    )

                    # Verify document was created
                    self.assertIsNotNone(created_doc.id)
                    self.assertEqual(
                        created_doc.document_name,
                        doc_data['document_name'],
                    )
                    self.assertEqual(created_doc.user_id, doc_data['user_id'])

            print(f'📊 Total documents created: {len(created_documents)}')

        except Exception as e:
            self.fail(f'Document creation test failed: {e}')

    def test_complete_workflow(self):
        """Test creating a complete workflow with all related data"""
        print('\n=== Testing Complete Workflow ===')

        # Generate IDs
        user_id = uuid.uuid4()
        conversation_id = uuid.uuid4()

        try:
            with self.database.sessionmaker() as session:
                # 1. Create User
                user = User(
                    id=user_id,
                    username='workflow_user',
                    password='secure_password_hash',
                    role='user',
                    email='workflow@example.com',
                )
                created_user = self.user_controller.insert(session, user)
                print(f'1️⃣ Created user: {created_user.username}')

                # 2. Create Conversation
                conversation = Conversation(
                    id=conversation_id,
                    user_id=user_id,
                    name_conver='Complete Workflow Test',
                    status='active',
                    language='English',
                )
                created_conv = self.conversation_controller.insert(
                    session, conversation,
                )
                print(f'2️⃣ Created conversation: {created_conv.name_conver}')

                # 3. Create Messages
                messages_data = [
                    ('user', 'Hi there! I need help with my project.'),
                    ('assistant', 'Hello! I\'d be happy to help. What kind of project are you working on?'),
                    ('user', 'It\'s a web application using FastAPI and PostgreSQL.'),
                    ('assistant', 'Great choice! FastAPI is excellent for APIs. What specific help do you need?'),
                ]

                created_messages = []
                for msg_type, content in messages_data:
                    message = Message(
                        id=uuid.uuid4(),
                        conversation_id=conversation_id,
                        type=msg_type,
                        content=content,
                    )
                    created_msg = self.message_controller.insert(
                        session, message,
                    )
                    created_messages.append(created_msg)
                    print(f'3️⃣ Created {msg_type} message: {content[:30]}...')

                # 4. Create Documents
                documents_data = [
                    ('FastAPI Documentation', 'https://fastapi.tiangolo.com/'),
                    ('PostgreSQL Guide', 'https://postgresql.org/docs/'),
                    ('Project README', 'https://github.com/user/project/readme.md'),
                ]

                created_documents = []
                for doc_name, link in documents_data:
                    document = Document(
                        id=uuid.uuid4(),
                        user_id=user_id,
                        document_name=doc_name,
                        version=1,
                        link=link,
                    )
                    created_doc = self.document_controller.insert(
                        session, document,
                    )
                    created_documents.append(created_doc)
                    print(f'4️⃣ Created document: {doc_name}')

                # 5. Verify relationships
                print('✅ Workflow complete:')
                print(f'- User: {created_user.username}')
                print(f'- Conversation: {created_conv.name_conver}')
                print(f'- Messages: {len(created_messages)} messages')
                print(f'- Documents: {len(created_documents)} documents')

                # Test history service with this data
                history_service = GettingHistoryService(
                    settings=self.settings.postgres,
                )
                input_data = GettingHistoryInput(
                    conversation_id=conversation_id,
                )
                result = history_service.process(input_data)
                history = result.history

                print(f'📚 Retrieved history: {len(history)} entries')

                # Verify history content
                self.assertEqual(len(history), 4)
                self.assertIn(
                    'user: Hi there! I need help with my project.', history,
                )
                self.assertIn(
                    "assistant: Hello! I'd be happy to help. What kind of project are you working on?", history,
                )

        except Exception as e:
            self.fail(f'Complete workflow test failed: {e}')


if __name__ == '__main__':
    # Run with verbose output
    unittest.main(verbosity=2)
