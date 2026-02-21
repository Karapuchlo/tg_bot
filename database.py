import sqlite3
from datetime import datetime
from typing import List, Tuple, Optional
from config import DATABASE_NAME


class Database:
    def __init__(self):
        self.conn = sqlite3.connect(DATABASE_NAME, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        """Создание необходимых таблиц"""
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS birthdays (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT NOT NULL,
                birth_date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                UNIQUE(user_id, name)
            )
        ''')
        self.conn.commit()

    def add_user(self, user_id: int, username: str = None,
                 first_name: str = None, last_name: str = None):
        """Добавление нового пользователя"""
        try:
            self.cursor.execute('''
                INSERT OR IGNORE INTO users (user_id, username, first_name, last_name)
                VALUES (?, ?, ?, ?)
            ''', (user_id, username, first_name, last_name))
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error adding user: {e}")
            return False

    def add_birthday(self, user_id: int, name: str, birth_date: str) -> Tuple[bool, str]:
        """Добавление дня рождения"""
        try:
            # Проверка существования записи
            self.cursor.execute('''
                SELECT id FROM birthdays WHERE user_id = ? AND name = ?
            ''', (user_id, name))

            if self.cursor.fetchone():
                return False, f"Запись с именем '{name}' уже существует"

            self.cursor.execute('''
                INSERT INTO birthdays (user_id, name, birth_date)
                VALUES (?, ?, ?)
            ''', (user_id, name, birth_date))
            self.conn.commit()
            return True, f"День рождения {name} успешно добавлен!"
        except sqlite3.Error as e:
            return False, f"Ошибка при добавлении: {e}"

    def delete_birthday(self, user_id: int, name: str) -> Tuple[bool, str]:
        """Удаление дня рождения по имени"""
        try:
            self.cursor.execute('''
                DELETE FROM birthdays 
                WHERE user_id = ? AND LOWER(name) = LOWER(?)
            ''', (user_id, name))

            if self.cursor.rowcount > 0:
                self.conn.commit()
                return True, f"Запись '{name}' успешно удалена!"
            else:
                return False, f"Запись с именем '{name}' не найдена"
        except sqlite3.Error as e:
            return False, f"Ошибка при удалении: {e}"

    def get_birthdays(self, user_id: int) -> List[Tuple[str, str]]:
        """Получение всех дней рождения пользователя"""
        self.cursor.execute('''
            SELECT name, birth_date FROM birthdays 
            WHERE user_id = ? 
            ORDER BY strftime('%m-%d', birth_date)
        ''', (user_id,))

        return self.cursor.fetchall()

    def get_upcoming_birthdays(self, days_ahead: int = 3) -> List[Tuple[int, str, str]]:
        """Получение ближайших дней рождения для всех пользователей"""
        today = datetime.now().date()

        # Получаем все дни рождения
        self.cursor.execute('''
            SELECT user_id, name, birth_date FROM birthdays
        ''')

        upcoming = []
        for user_id, name, birth_date in self.cursor.fetchall():
            birth_date = datetime.strptime(birth_date, '%Y-%m-%d').date()

            # Создаем дату в текущем году
            birthday_this_year = birth_date.replace(year=today.year)

            # Если день рождения уже прошел в этом году, берем следующий год
            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(year=today.year + 1)

            # Вычисляем разницу в днях
            days_until = (birthday_this_year - today).days

            if 0 <= days_until <= days_ahead:
                upcoming.append((user_id, name, birth_date, days_until))

        return upcoming

    def close(self):
        """Закрытие соединения с БД"""
        self.conn.close()