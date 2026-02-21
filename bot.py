import logging
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.contrib.middlewares.logging import LoggingMiddleware
from aiogram.types import ParseMode
from aiogram.utils import executor

from config import BOT_TOKEN
from database import Database
from utils import validate_date, validate_name, format_birthday_list
from keyboards import get_main_keyboard, get_cancel_keyboard
from reminders import ReminderService

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)
dp.middleware.setup(LoggingMiddleware())

# Инициализация базы данных
db = Database()

# Инициализация сервиса напоминаний
reminder_service = ReminderService(bot)

# Состояния пользователей
user_states = {}


# Команда /start
@dp.message_handler(commands=['start'])
async def cmd_start(message: types.Message):
    user = message.from_user
    db.add_user(
        user_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name
    )

    welcome_text = (
        f"👋 Привет, {user.first_name}!\n\n"
        "Я бот для управления днями рождения. Я помогу тебе:\n"
        "• Сохранять дни рождения друзей\n"
        "• Напоминать о приближающихся праздниках\n"
        "• Управлять списком именинников\n\n"
        "Используй команды или кнопки ниже для работы со мной!"
    )

    await message.reply(welcome_text, reply_markup=get_main_keyboard())


# Команда /help
@dp.message_handler(commands=['help'])
@dp.message_handler(lambda message: message.text == "Помощь")
async def cmd_help(message: types.Message):
    help_text = (
        "**Доступные команды:**\n\n"
        "/start - Начать работу с ботом\n"
        "/help - Показать это сообщение\n"
        "/add - Добавить день рождения\n"
        "/list - Показать все дни рождения\n"
        "/delete - Удалить день рождения\n\n"
        "**Как добавить день рождения:**\n"
        "1. Нажми кнопку Добавить\n"
        "2. Введи имя именинника\n"
        "3. Введи дату в формате ДД.ММ.ГГГГ\n\n"
        "**Как удалить день рождения:**\n"
        "1. Нажми кнопку  Удалить\n"
        "2. Введи имя именинника для удаления\n\n"
        "Я буду напоминать тебе о днях рождения за 3 дня до события и в день рождения!"
    )

    await message.reply(help_text, parse_mode=ParseMode.MARKDOWN)


# Команда /list
@dp.message_handler(commands=['list'])
@dp.message_handler(lambda message: message.text == " Список ДР")
async def cmd_list(message: types.Message):
    birthdays = db.get_birthdays(message.from_user.id)
    formatted_list = format_birthday_list(birthdays)
    await message.reply(formatted_list, parse_mode=ParseMode.MARKDOWN)


# Команда /add
@dp.message_handler(commands=['add'])
@dp.message_handler(lambda message: message.text == " Добавить")
async def cmd_add(message: types.Message):
    user_states[message.from_user.id] = {'action': 'waiting_for_name'}
    await message.reply(
        "Введите имя именинника:",
        reply_markup=get_cancel_keyboard()
    )


# Команда /delete
@dp.message_handler(commands=['delete'])
@dp.message_handler(lambda message: message.text == "Удалить")
async def cmd_delete(message: types.Message):
    user_states[message.from_user.id] = {'action': 'waiting_for_delete_name'}
    await message.reply(
        "Введите имя именинника, которого нужно удалить:",
        reply_markup=get_cancel_keyboard()
    )


# Обработка отмены
@dp.message_handler(lambda message: message.text == " Отмена")
async def cmd_cancel(message: types.Message):
    if message.from_user.id in user_states:
        del user_states[message.from_user.id]
    await message.reply("Действие отменено", reply_markup=get_main_keyboard())


# Обработка текстовых сообщений (состояния)
@dp.message_handler()
async def handle_message(message: types.Message):
    user_id = message.from_user.id

    # Проверяем, находится ли пользователь в каком-либо состоянии
    if user_id in user_states:
        state = user_states[user_id]

        if state['action'] == 'waiting_for_name':
            # Сохраняем имя и переходим к ожиданию даты
            if not validate_name(message.text):
                await message.reply(
                    " Некорректное имя. Используйте только буквы, пробелы, дефисы и точки.\n"
                    "Попробуйте еще раз:"
                )
                return

            user_states[user_id] = {
                'action': 'waiting_for_date',
                'name': message.text.strip()
            }
            await message.reply(
                f"Имя '{message.text}' сохранено.\nТеперь введите дату рождения в формате ДД.ММ.ГГГГ:"
            )

        elif state['action'] == 'waiting_for_date':
            # Проверяем дату и сохраняем запись
            validated_date = validate_date(message.text)

            if not validated_date:
                await message.reply(
                    " Некорректный формат даты. Используйте формат ДД.ММ.ГГГГ (например, 31.12.2024)\n"
                    "Попробуйте еще раз:"
                )
                return

            # Сохраняем в базу
            success, msg = db.add_birthday(user_id, state['name'], validated_date)

            if success:
                # Очищаем состояние
                del user_states[user_id]
                await message.reply(
                    f" {msg}",
                    reply_markup=get_main_keyboard()
                )
            else:
                await message.reply(
                    f" {msg}\n\nПопробуйте снова через /add",
                    reply_markup=get_main_keyboard()
                )
                del user_states[user_id]

        elif state['action'] == 'waiting_for_delete_name':
            # Удаляем запись по имени
            if not validate_name(message.text):
                await message.reply(
                    "Некорректное имя. Попробуйте еще раз:"
                )
                return

            success, msg = db.delete_birthday(user_id, message.text.strip())

            del user_states[user_id]
            await message.reply(
                f"{'ok' if success else 'wrong'} {msg}",
                reply_markup=get_main_keyboard()
            )

    else:
        # Если нет активного состояния, показываем подсказку
        await message.reply(
            "Используйте команды или кнопки для работы со мной.\n"
            "Например: /help для получения справки",
            reply_markup=get_main_keyboard()
        )


# Запуск бота
async def on_startup(dp):
    """Действия при запуске бота"""
    asyncio.create_task(reminder_service.reminder_loop())
    logging.info("Бот запущен!")


async def on_shutdown(dp):
    """Действия при остановке бота"""
    reminder_service.stop()
    db.close()
    await bot.close()
    logging.info("Бот остановлен!")


if __name__ == '__main__':
    from aiogram import executor

    executor.start_polling(
        dp,
        skip_updates=True,
        on_startup=on_startup,
        on_shutdown=on_shutdown
    )