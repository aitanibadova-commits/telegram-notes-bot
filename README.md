# 📝 Telegram Notes Bot

A Telegram bot that keeps your notes and sends reminders.

![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![aiogram](https://img.shields.io/badge/aiogram-3.x-2CA5E0?logo=telegram&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Tests](https://github.com/aitanibadova-commits/telegram-notes-bot/actions/workflows/tests.yml/badge.svg)

## What it does

| Command | |
|---|---|
| any text | saved as a note |
| `/add text` | save a note |
| `/list` | show notes, numbered |
| `/del 2` | delete note #2 |
| `/clear` | delete all notes |
| `/remind 30m Call mom` | reminder in 30 minutes |
| `/remind 1h30m Check the oven` | in 1 h 30 min |
| `/remind 18:45 Gym` | at 18:45 (tomorrow if that time has passed) |
| `/reminders` | upcoming reminders |

Reminders are stored in SQLite and checked by a background task, so they survive restarts.

## Run

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy the token.
2. Set up:

```bash
git clone https://github.com/aitanibadova-commits/telegram-notes-bot
cd telegram-notes-bot
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # put your token into .env
python -m bot.main
```

### With Docker

```bash
docker build -t notes-bot .
docker run -d --env-file .env -v notes-data:/data notes-bot
```

## Project structure

```
bot/
  main.py        startup, polling, reminder loop
  handlers.py    command handlers (aiogram Router)
  storage.py     SQLite: notes and reminders
  timeparse.py   "30m", "2h15m", "18:45" -> datetime
tests/           pytest, no Telegram connection needed
```

## Tests

```bash
pip install pytest
pytest
```

## License

MIT
