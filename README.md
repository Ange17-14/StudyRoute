# Study Route — сайт как основной ИИ, Telegram для заявок и уведомлений

В этой версии проекта:
- сайт остаётся основным AI-консультантом
- после общения на сайте абитуриент может перейти в Telegram и оставить заявку
- Telegram используется только для заявок и дальнейших уведомлений
- в базе сохраняются `telegram_chat_id` и `telegram_username`
- можно позже отправлять абитуриенту дату посещения колледжа, список документов и другие сообщения

## Как работает сценарий

1. Абитуриент общается с ИИ на сайте.
2. На сайте нажимает кнопку **«Оставить заявку и получить информацию в Telegram»**.
3. Открывается бот `@StudyRouteBot` с привязкой к заявке с сайта.
4. В Telegram пользователь нажимает Start и отправляет заявку в формате:
   `ФИО; телефон; город; интересующее направление`
5. Заявка сохраняется в SQLite.
6. После этого можно отправлять уведомления в Telegram.

## Установка

```bash
python -m venv venv
```

### Windows
```bash
venv\Scripts\activate
```

### Установка зависимостей
```bash
pip install -r requirements.txt
```

## Настройка `.env`

Скопируй `.env.example` в `.env` и заполни:

```env
OPENROUTER_API_KEY=твой_ключ_openrouter
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openrouter/free
APP_URL=http://127.0.0.1:8000
APP_TITLE=Study Route
TELEGRAM_BOT_TOKEN=твой_токен_бота
TELEGRAM_BOT_USERNAME=StudyRouteBot
```

## Запуск сайта

```bash
python run.py
```

Открыть в браузере:

```text
http://127.0.0.1:8000
```

## Запуск Telegram-бота

Во втором терминале:

```bash
python apptelegram_bot.py
```

## Как отправить уведомление в Telegram

После того как пользователь оставил заявку в Telegram, можно отправить сообщение через API проекта:

```http
POST /api/telegram/notify
Content-Type: application/json

{
  "applicant_id": 1,
  "text": "Приглашаем вас посетить колледж 15 мая в 14:00. Возьмите удостоверение личности."
}
```

## Важно

- сайт нужно открывать только через сервер
- бот сможет писать пользователю в Telegram только после того, как пользователь сам нажмёт Start у бота
- если старая база уже существует, проект сам добавит недостающие Telegram-поля в таблицу `applicants`
