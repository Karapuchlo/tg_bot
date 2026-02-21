import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv('BOT_TOKEN')
DATABASE_NAME = 'birthdays.db'
REMINDER_DAYS = 3  # За сколько дней напоминать