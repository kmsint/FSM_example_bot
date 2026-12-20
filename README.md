# FSM_example_bot

Учебный бот на `aiogram` 3: анкета на машине состояний (FSM). Бот спрашивает имя, возраст, пол, фото, образование и согласие на новости, а по команде `/showdata` показывает собранную анкету. Данные хранятся в памяти, поэтому после перезапуска бота пропадают.

Бот используется в разделе про деплой курса [«Телеграм-боты на Python и AIOgram. Введение в профессию» на Stepik](https://stepik.org/120924): его переносят на сервер, запускают как systemd-службу и обновляют через `git pull`.

## Запуск

Нужен Python 3.12 или новее и токен бота от [@BotFather](https://t.me/BotFather).

```bash
git clone https://github.com/kmsint/FSM_example_bot.git
cd FSM_example_bot
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # впишите в .env токен своего бота
python3 main.py
```

Файл `.env` с токеном в git не попадает (он перечислен в `.gitignore`), в репозитории лежит только образец `.env.example`.

## Тесты

```bash
pip install -r requirements-dev.txt
python3 -m pytest
```

Тесты работают без сети и без токена: Telegram заменён заглушкой, боту скармливаются поддельные апдейты.

## Старые клоны

До декабря 2026 бот был написан на `aiogram` 2.24 (файл `bot.py`). Эта версия помечена тегом `pre-2026-update`: `git checkout pre-2026-update`.
