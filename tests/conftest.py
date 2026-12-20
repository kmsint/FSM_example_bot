"""Offline helpers: a Bot with a fake session, so no token and no network are needed."""
import datetime
import sys
from pathlib import Path

import pytest
from aiogram import Bot
from aiogram.client.session.base import BaseSession
from aiogram.methods import DeleteMessage
from aiogram.types import Chat, Message, User

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Shape of a real token (digits, colon, 35 symbols), but not a working one.
FAKE_TOKEN = '123456789:' + 'A' * 35


class FakeSession(BaseSession):
    """Records every Bot API call instead of sending it over the network."""

    def __init__(self) -> None:
        super().__init__()
        self.calls: list = []

    async def close(self) -> None:
        pass

    async def stream_content(self, *args, **kwargs):
        raise NotImplementedError

    async def make_request(self, bot, method, timeout=None):
        self.calls.append(method)
        if isinstance(method, DeleteMessage):
            return True
        chat_id = getattr(method, 'chat_id', 1)
        message = Message(
            message_id=len(self.calls),
            date=datetime.datetime.now(datetime.timezone.utc),
            chat=Chat(id=chat_id if isinstance(chat_id, int) else 1,
                      type='private'),
            from_user=User(id=999, is_bot=True, first_name='bot'),
            text=getattr(method, 'text', None),
        )
        return message


@pytest.fixture
def session() -> FakeSession:
    return FakeSession()


@pytest.fixture
def bot(session: FakeSession) -> Bot:
    return Bot(token=FAKE_TOKEN, session=session)
