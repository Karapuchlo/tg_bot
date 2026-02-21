from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_main_keyboard():
    """Основная клавиатура"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(
        KeyboardButton(" Список ДР"),
        KeyboardButton(" Добавить")
    )
    keyboard.add(
        KeyboardButton(" Удалить"),
        KeyboardButton(" Помощь")
    )
    return keyboard

def get_cancel_keyboard():
    """Клавиатура для отмены действия"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(KeyboardButton("Отмена"))
    return keyboard