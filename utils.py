from datetime import datetime
from typing import Optional


def validate_date(date_str: str) -> Optional[str]:
    """
    Проверка корректности даты
    Поддерживаемые форматы: ДД.ММ.ГГГГ, ДД-ММ-ГГГГ, ГГГГ-ММ-ДД
    """
    formats = [
        '%d.%m.%Y',  # 31.12.2024
        '%d-%m-%Y',  # 31-12-2024
        '%Y-%m-%d',  # 2024-12-31
        '%d/%m/%Y',  # 31/12/2024
    ]

    for fmt in formats:
        try:
            date = datetime.strptime(date_str, fmt)
            # Проверка, что дата не слишком старая (не ранее 1900 года)
            if date.year < 1900:
                return None
            # Возвращаем в едином формате для БД
            return date.strftime('%Y-%m-%d')
        except ValueError:
            continue

    return None


def validate_name(name: str) -> bool:
    """Проверка имени"""
    if not name or len(name.strip()) == 0:
        return False
    if len(name) > 50:  # Ограничение длины
        return False
    # Разрешаем буквы, пробелы, дефисы и точки
    return all(c.isalpha() or c.isspace() or c in '-.' for c in name)


def format_birthday_list(birthdays: list) -> str:
    """Форматирование списка дней рождения"""
    if not birthdays:
        return "📅 У вас пока нет сохраненных дней рождения"

    result = "🎂 **Ваши дни рождения:**\n\n"

    # Сортируем по дате
    birthdays.sort(key=lambda x: datetime.strptime(x[1], '%Y-%m-%d').strftime('%m-%d'))

    for name, date_str in birthdays:
        date = datetime.strptime(date_str, '%Y-%m-%d')
        formatted_date = date.strftime('%d.%m.%Y')
        result += f"• **{name}** — {formatted_date}\n"

    return result