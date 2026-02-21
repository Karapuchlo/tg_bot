import asyncio
from datetime import datetime
from aiogram import Bot
from database import Database


class ReminderService:
    def __init__(self, bot: Bot):
        self.bot = bot
        self.db = Database()
        self.is_running = False

    async def check_and_send_reminders(self):
        """Проверка и отправка напоминаний"""
        upcoming = self.db.get_upcoming_birthdays()

        for user_id, name, birth_date, days_until in upcoming:
            try:
                if days_until == 0:
                    message = f" **СЕГОДНЯ ДЕНЬ РОЖДЕНИЯ!** \n\nУ {name} сегодня праздник! Не забудьте поздравить!"
                elif days_until == 1:
                    message = f"**Напоминание**\n\nЗавтра день рождения у **{name}**!"
                else:
                    message = f"**Напоминание**\n\nЧерез {days_until} дня день рождения у **{name}**!"

                await self.bot.send_message(
                    chat_id=user_id,
                    text=message,
                    parse_mode='Markdown'
                )
            except Exception as e:
                print(f"Error sending reminder to user {user_id}: {e}")

    async def reminder_loop(self):
        """Цикл проверки напоминаний"""
        self.is_running = True
        while self.is_running:
            now = datetime.now()
            # Проверяем каждый день в 9 утра
            if now.hour == 9 and now.minute == 0:
                await self.check_and_send_reminders()
                # Ждем минуту, чтобы не повторять проверку
                await asyncio.sleep(60)
            await asyncio.sleep(30)  # Проверяем каждые 30 секунд

    def stop(self):
        """Остановка сервиса напоминаний"""
        self.is_running = False
        self.db.close()