from typing import List

SPECIALTIES = [
    {
        "name": "Программное обеспечение",
        "keywords": ["it", "айти", "код", "python", "разработка", "backend", "frontend", "программист"],
        "description": "Подходит тем, кто любит логику, алгоритмы и создание приложений.",
    },
    {
        "name": "Оператор беспилотных летательных аппаратов",
        "keywords": ["пилотирование", "техническое обслуживание", "картография", "безопасность", "регуляция", "обработка данных"],
        "description": "Для тех, кто хочет защищать данные, сети и цифровые системы.",
    },
    {
        "name": "Техническое обслуживание",
        "keywords": ["ремонт", "эксплуатация", "механика", "отрасли", "ремонтирование", "обслуживание", "электронника"],
        "description": "Для тех, кому интересно техническое обслуживание, ремонт электротехники.",
    },
    {
        "name": "Веб-разработка",
        "keywords": ["дизайн", "ui", "ux", "интерфейс", "визуал", "креатив"],
        "description": "Для тех, кто любит визуальные решения, интерфейсы и удобство продукта.",
    },
    {
        "name": "Менеджмент",
        "keywords": ["маркетинг", "планирование", "менеджмент", "бизнес", "экономика", "управление"],
        "description": "Для тех, кто хочет управлять и организовывать бизнес-процессы.",
    },
    {
        "name": "Системы информационной безопасности",
        "keywords": ["защита", "данные", "безопасность", "структуры", "отросли", "бренд"],
        "description": "Для тех, кто хочет играть ключевую роль в обеспечении безопасности данных.",
    },
]

def recommend_specialties(user_text: str) -> List[str]:
    text = user_text.lower()
    scored: list[tuple[str, int]] = []
    for item in SPECIALTIES:
        score = sum(1 for kw in item["keywords"] if kw in text)
        if score > 0:
            scored.append((item["name"], score))
    scored.sort(key=lambda x: x[1], reverse=True)
    if scored:
        return [name for name, _ in scored[:3]]
    return ["Программирование", "Кибербезопасность", "Data Science"]


def specialties_context() -> str:
    return "\n".join(f'- {x["name"]}: {x["description"]}' for x in SPECIALTIES)
