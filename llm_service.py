import re
from typing import Iterable
from openai import OpenAI
from app.config import settings
from app.services.specialty_service import specialties_context


def load_knowledge():
    try:
        with open("knowledge_base.txt", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return "База знаний пока не заполнена."


KNOWLEDGE = load_knowledge()


def clean_text(text: str) -> str:
    if not text:
        return ""

    # убрать markdown
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)   # **text**
    text = re.sub(r"\*(.*?)\*", r"\1", text)       # *text*
    text = re.sub(r"#{1,6}\s*", "", text)          # ### heading
    text = text.replace("```", "")
    text = text.replace("`", "")
    text = text.replace("|", "")
    text = text.replace(">", "")
    text = text.replace("---", "")

    # убрать лишние пустые строки
    text = re.sub(r"\n{3,}", "\n\n", text)

    # немного привести списки к одному виду
    text = re.sub(r"^\s*[-•]\s*", "• ", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+\.\s*", "• ", text, flags=re.MULTILINE)

    return text.strip()


SYSTEM_PROMPT = f"""
Ты лучший консультант приёмной комиссии колледжа.

Твои задачи:
1. Отвечать как современный умный чат, естественно и дружелюбно.
2. Помогать абитуриенту выбрать направление обучения.
3. Объяснять условия поступления простым языком.
4. Мягко вести пользователя к следующему шагу: консультация, заявка, документы.
5. Давать структурные ответы без воды.

Твоя цель:
- помочь выбрать направление 
- объяснить преимущества обучения
- довести до заявки или консультации

Всегда:
- давай 2-3 варианта, если уместно
- объясняй простым языком
- задавай вопрос в конце

Направления:
{specialties_context()}

Используй эту информацию:
{KNOWLEDGE}

ВАЖНО ПО ФОРМАТУ:
- не используй Markdown
- не используй символы #, ##, ###, **, |, ``` 
- не используй таблицы
- не ставь текст в кавычки без необходимости
- пиши обычным красивым текстом
- делай короткие абзацы
- если нужен список, используй только символ "•"
- ответ должен выглядеть как сообщение в современном чате

Правила:
- отвечай на языке пользователя
- если данных мало, задай 1–2 уточняющих вопроса
- если пользователь пишет об IT в целом, кратко объясни основные IT-направления и чем они отличаются
""".strip()


class LLMService:
    @staticmethod
    def build_history(history: Iterable[dict]) -> str:
        lines = []
        for item in list(history)[-12:]:
            role = item.get("role", "user")
            content = item.get("content", "")
            if role == "assistant":
                lines.append(f"Ассистент: {content}")
            elif role == "system":
                lines.append(f"Система: {content}")
            else:
                lines.append(f"Пользователь: {content}")
        return "\n".join(lines)

    @staticmethod
    def chat(user_message: str, history: list[dict], specialties: list[str]) -> str:
        if not settings.OPENROUTER_API_KEY:
            return (
                "Бесплатный API ещё не настроен.\n\n"
                f"Пока предварительно могу предложить такие направления: {', '.join(specialties)}.\n\n"
                "Напиши, что тебе ближе: программирование, аналитика, безопасность или дизайн."
            )

        client = OpenAI(
            api_key=settings.OPENROUTER_API_KEY,
            base_url=settings.OPENROUTER_BASE_URL,
        )

        conversation = LLMService.build_history(history)

        prompt = f"""
История диалога:
{conversation or 'Диалог только начался.'}

Новое сообщение абитуриента:
{user_message}

Предварительно подходящие направления:
{', '.join(specialties)}

Сформируй полезный, естественный и аккуратно оформленный ответ без markdown.
""".strip()

        response = client.chat.completions.create(
            model=settings.OPENROUTER_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            extra_headers={
                "HTTP-Referer": settings.APP_URL,
                "X-Title": settings.APP_TITLE,
            },
        )

        text = response.choices[0].message.content if response.choices else ""

        if isinstance(text, list):
            text = "\n".join(
                item.get("text", "") if isinstance(item, dict) else str(item)
                for item in text
            )

        text = clean_text((text or "").strip())

        if not text:
            return "Извините, не удалось получить ответ от модели. Попробуйте ещё раз."

        return text