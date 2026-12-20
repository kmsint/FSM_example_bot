"""Smoke test of main.py: import it, walk the whole FSM form with fake updates."""
import asyncio
import datetime
import importlib

import pytest
from aiogram.types import CallbackQuery, Chat, Message, PhotoSize, Update, User

from conftest import FAKE_TOKEN

USER = User(id=1, is_bot=False, first_name='Test')
CHAT = Chat(id=1, type='private')


@pytest.fixture
def main(monkeypatch):
    monkeypatch.setenv('BOT_TOKEN', FAKE_TOKEN)
    import main as module
    return importlib.reload(module)


def message(update_id: int, **fields) -> Update:
    return Update(
        update_id=update_id,
        message=Message(
            message_id=update_id,
            date=datetime.datetime.now(datetime.timezone.utc),
            chat=CHAT,
            from_user=USER,
            **fields,
        ),
    )


def command(update_id: int, text: str) -> Update:
    length = len(text.split()[0])
    return message(update_id, text=text, entities=[
        {'type': 'bot_command', 'offset': 0, 'length': length}])


def press(update_id: int, data: str) -> Update:
    origin = Message(
        message_id=500 + update_id,
        date=datetime.datetime.now(datetime.timezone.utc),
        chat=CHAT,
        from_user=User(id=999, is_bot=True, first_name='bot'),
        text='buttons',
    )
    return Update(
        update_id=update_id,
        callback_query=CallbackQuery(
            id=str(update_id), from_user=USER, chat_instance='x',
            message=origin, data=data),
    )


def texts(session) -> list[str]:
    return [getattr(call, 'text', None) or getattr(call, 'caption', None) or ''
            for call in session.calls]


def test_config_reads_token_through_environs(main):
    assert main.BOT_TOKEN == FAKE_TOKEN


async def feed(main, bot, *updates: Update) -> None:
    for update in updates:
        await main.dp.feed_update(bot, update)


def test_start_and_unknown_text(main, bot, session):
    asyncio.run(feed(main, bot, command(1, '/start'), message(2, text='hello')))
    sent = texts(session)
    assert 'FSM' in sent[0]
    assert sent[1] == 'Извините, моя твоя не понимать'


def test_age_filter_survives_non_text_message(main, bot, session):
    """A photo instead of an age must hit the warning, not crash the filter."""
    photo = [PhotoSize(file_id='f', file_unique_id='u', width=1, height=1)]
    asyncio.run(feed(
        main, bot,
        command(1, '/fillform'),
        message(2, text='Ivan'),
        message(3, photo=photo),
        message(4, text='3'),
        message(5, text='121'),
        message(6, text='abc'),
    ))
    sent = texts(session)
    assert sent[0] == 'Пожалуйста, введите ваше имя'
    assert sent[1].endswith('введите ваш возраст')
    assert sent[2:] == ['Возраст должен быть целым числом от 4 до 120\n\n'
                        'Попробуйте еще раз\n\nЕсли вы хотите прервать '
                        'заполнение анкеты - отправьте команду /cancel'] * 4


def test_full_form_then_showdata(main, bot, session):
    photo = [PhotoSize(file_id='f', file_unique_id='u', width=1, height=1)]
    asyncio.run(feed(
        main, bot,
        command(1, '/fillform'),
        message(2, text='Ivan'),
        message(3, text='4'),
        press(4, 'male'),
        message(5, photo=photo),
        press(6, 'higher'),
        press(7, 'yes_news'),
        command(8, '/showdata'),
    ))
    assert main.user_dict[1]['name'] == 'Ivan'
    assert main.user_dict[1]['age'] == '4'
    assert main.user_dict[1]['wish_news'] is True
    last = session.calls[-1]
    assert type(last).__name__ == 'SendPhoto'
    assert 'Имя: Ivan' in last.caption
    assert 'Возраст: 4' in last.caption


@pytest.mark.parametrize('age, accepted', [
    ('3', False), ('4', True), ('120', True), ('121', False), ('-5', False)])
def test_age_bounds(main, bot, session, age, accepted):
    asyncio.run(feed(main, bot, command(1, '/fillform'),
                     message(2, text='Ivan'), message(3, text=age)))
    expected = 'Спасибо!\n\nУкажите ваш пол' if accepted else (
        'Возраст должен быть целым числом от 4 до 120')
    assert texts(session)[-1].startswith(expected)
