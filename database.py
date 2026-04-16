# database.py
# Работает с SQLite через aiosqlite: инициализация, добавление пользователей и работа с баллами.

import aiosqlite
from typing import List, Tuple
from pathlib import Path
import os

from config import DB_PATH

async def init_db() -> None:
    """Создаёт базу данных, если её ещё нет."""
    db_folder = DB_PATH.parent
    db_folder.mkdir(parents=True, exist_ok=True)

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            '''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                points INTEGER DEFAULT 0
            )
            '''
        )
        await db.execute(
            '''
            CREATE TABLE IF NOT EXISTS promotions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                image_url TEXT DEFAULT ''
            )
            '''
        )
        await db.execute(
            '''
            CREATE TABLE IF NOT EXISTS site_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                points INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            '''
        )
        await db.execute(
            '''
            CREATE TABLE IF NOT EXISTS site_settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
            '''
        )
        await db.execute(
            '''
            CREATE TABLE IF NOT EXISTS portfolio_categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                display_order INTEGER DEFAULT 0
            )
            '''
        )
        await db.execute(
            '''
            CREATE TABLE IF NOT EXISTS portfolio_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                image_url TEXT NOT NULL,
                title TEXT DEFAULT '',
                description TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES portfolio_categories(id) ON DELETE CASCADE
            )
            '''
        )
        await db.execute(
            '''
            CREATE TABLE IF NOT EXISTS sketch_categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                display_order INTEGER DEFAULT 0
            )
            '''
        )
        await db.execute(
            '''
            CREATE TABLE IF NOT EXISTS sketch_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                image_url TEXT NOT NULL,
                title TEXT DEFAULT '',
                description TEXT DEFAULT '',
                price TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES sketch_categories(id) ON DELETE CASCADE
            )
            '''
        )
        await db.execute(
            '''
            CREATE TABLE IF NOT EXISTS gallery_slides (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                image_url TEXT NOT NULL,
                title TEXT DEFAULT '',
                display_order INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            '''
        )
        # Инициализируем категории портфолио, если их нет
        cursor = await db.execute('SELECT COUNT(*) FROM portfolio_categories')
        count = await cursor.fetchone()
        if count[0] == 0:
            categories = [
                ('Цветные тату', 1),
                ('Чёрно-белое тату', 2),
                ('Геометрия', 3),
                ('Реализм', 4),
                ('Минимализм', 5),
            ]
            for name, order in categories:
                await db.execute(
                    'INSERT INTO portfolio_categories (name, display_order) VALUES (?, ?)',
                    (name, order)
                )
        
        # Инициализируем категории эскизов, если их нет
        cursor = await db.execute('SELECT COUNT(*) FROM sketch_categories')
        count = await cursor.fetchone()
        if count[0] == 0:
            sketch_categories = [
                ('Руки', 1),
                ('Ноги', 2),
                ('Спина', 3),
                ('Грудь', 4),
                ('Шея', 5),
                ('Талия', 6),
            ]
            for name, order in sketch_categories:
                await db.execute(
                    'INSERT INTO sketch_categories (name, display_order) VALUES (?, ?)',
                    (name, order)
                )
        
        # Обновляем категорию "Маленькие" на "Талия" если она существует
        await db.execute(
            'UPDATE sketch_categories SET name = ? WHERE name = ?',
            ('Талия', 'Маленькие')
        )
        await db.commit()

async def add_user(user_id: int, username: str | None = None) -> None:
    """Добавляет нового пользователя в базу или обновляет имя, если уже есть."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            '''
            INSERT INTO users (user_id, username, points)
            VALUES (?, ?, 0)
            ON CONFLICT(user_id) DO UPDATE SET username = excluded.username
            ''',
            (user_id, username or '')
        )
        await db.commit()

async def get_points(user_id: int) -> int:
    """Возвращает количество баллов для клиента."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT points FROM users WHERE user_id = ?',
            (user_id,)
        )
        row = await cursor.fetchone()
        return int(row[0]) if row else 0

async def add_points(user_id: int, amount: int) -> int:
    """Начисляет баллы пользователю и возвращает новый баланс."""
    await add_user(user_id, None)  # если пользователя ещё нет, добавим

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            'UPDATE users SET points = points + ? WHERE user_id = ?',
            (amount, user_id)
        )
        await db.commit()

        cursor = await db.execute(
            'SELECT points FROM users WHERE user_id = ?',
            (user_id,)
        )
        row = await cursor.fetchone()
        return int(row[0]) if row else 0

async def get_all_users() -> List[Tuple[int, str, int]]:
    """Возвращает всех пользователей из базы: user_id, username, points."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT user_id, username, points FROM users'
        )
        rows = await cursor.fetchall()
        return [(int(row[0]), row[1], int(row[2])) for row in rows]

async def add_promotion(title: str, description: str, image_url: str | None = None) -> int:
    """Добавляет новую акцию в базу и возвращает её ID."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'INSERT INTO promotions (title, description, image_url) VALUES (?, ?, ?)',
            (title.strip(), description.strip(), (image_url or '').strip())
        )
        await db.commit()
        return cursor.lastrowid

async def update_promotion(promo_id: int, title: str, description: str, image_url: str | None = None) -> None:
    """Обновляет данные акции."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            'UPDATE promotions SET title = ?, description = ?, image_url = ? WHERE id = ?',
            (title.strip(), description.strip(), (image_url or '').strip(), promo_id)
        )
        await db.commit()

async def delete_promotion(promo_id: int) -> None:
    """Удаляет акцию по ID."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('DELETE FROM promotions WHERE id = ?', (promo_id,))
        await db.commit()

async def get_promotions() -> List[Tuple[int, str, str, str]]:
    """Возвращает все активные акции из базы."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute('SELECT id, title, description, image_url FROM promotions ORDER BY id')
        rows = await cursor.fetchall()
        return [(int(row[0]), row[1], row[2], row[3] or '') for row in rows]

async def create_site_user(username: str, email: str, password_hash: str) -> int:
    """Создаёт пользователя сайта и возвращает его ID."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'INSERT INTO site_users (username, email, password_hash) VALUES (?, ?, ?)',
            (username.strip(), email.strip().lower(), password_hash)
        )
        await db.commit()
        return cursor.lastrowid

async def get_site_user_by_username_or_email(identifier: str):
    """Находит пользователя сайта по username или email."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT id, username, email, password_hash, points FROM site_users WHERE username = ? OR email = ? LIMIT 1',
            (identifier.strip(), identifier.strip().lower())
        )
        row = await cursor.fetchone()
        return None if row is None else {
            'id': int(row[0]),
            'username': row[1],
            'email': row[2],
            'password_hash': row[3],
            'points': int(row[4]),
        }

async def get_site_user_by_id(user_id: int):
    """Возвращает пользователя сайта по ID."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT id, username, email, password_hash, points FROM site_users WHERE id = ? LIMIT 1',
            (user_id,)
        )
        row = await cursor.fetchone()
        return None if row is None else {
            'id': int(row[0]),
            'username': row[1],
            'email': row[2],
            'password_hash': row[3],
            'points': int(row[4]),
        }

async def get_site_users() -> List[Tuple[int, str, str, int, str]]:
    """Возвращает всех зарегистрированных пользователей сайта."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute('SELECT id, username, email, points, created_at FROM site_users ORDER BY id')
        rows = await cursor.fetchall()
        return [(int(row[0]), row[1], row[2], int(row[3]), row[4]) for row in rows]

async def update_site_user_points(user_id: int, points: int) -> None:
    """Устанавливает количество баллов пользователя сайта."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('UPDATE site_users SET points = ? WHERE id = ?', (points, user_id))
        await db.commit()

async def add_site_points(user_id: int, amount: int) -> int:
    """Начисляет баллы пользователю сайта и возвращает новый баланс."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('UPDATE site_users SET points = points + ? WHERE id = ?', (amount, user_id))
        await db.commit()
        cursor = await db.execute('SELECT points FROM site_users WHERE id = ?', (user_id,))
        row = await cursor.fetchone()
        return int(row[0]) if row else 0

async def delete_site_user(user_id: int) -> None:
    """Удаляет пользователя сайта."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('DELETE FROM site_users WHERE id = ?', (user_id,))
        await db.commit()

async def get_site_setting(key: str) -> str | None:
    """Возвращает значение настройки сайта по ключу."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute('SELECT value FROM site_settings WHERE key = ? LIMIT 1', (key,))
        row = await cursor.fetchone()
        return row[0] if row else None

async def set_site_setting(key: str, value: str) -> None:
    """Сохраняет значение настройки сайта."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            'INSERT INTO site_settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value',
            (key, value)
        )
        await db.commit()

async def get_site_settings() -> dict[str, str]:
    """Возвращает все настройки сайта."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute('SELECT key, value FROM site_settings')
        rows = await cursor.fetchall()
        return {row[0]: row[1] for row in rows}


# ==================== Портфолио ====================

async def get_portfolio_categories() -> List[Tuple[int, str, int]]:
    """Возвращает все категории портфолио."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT id, name, display_order FROM portfolio_categories ORDER BY display_order'
        )
        rows = await cursor.fetchall()
        return [(int(row[0]), row[1], int(row[2])) for row in rows]


async def get_portfolio_items_by_category(category_id: int) -> List[Tuple[int, int, str, str, str, str]]:
    """Возвращает все элементы портфолио для категории."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT id, category_id, image_url, title, description, created_at FROM portfolio_items WHERE category_id = ? ORDER BY created_at DESC',
            (category_id,)
        )
        rows = await cursor.fetchall()
        return [(int(row[0]), int(row[1]), row[2], row[3], row[4], row[5]) for row in rows]


async def get_all_portfolio_items() -> List[Tuple[int, int, str, str, str, str]]:
    """Возвращает все элементы портфолио."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT id, category_id, image_url, title, description, created_at FROM portfolio_items ORDER BY category_id, created_at DESC'
        )
        rows = await cursor.fetchall()
        return [(int(row[0]), int(row[1]), row[2], row[3], row[4], row[5]) for row in rows]


async def add_portfolio_item(category_id: int, image_url: str, title: str = '', description: str = '') -> int:
    """Добавляет новый элемент портфолио и возвращает его ID."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'INSERT INTO portfolio_items (category_id, image_url, title, description) VALUES (?, ?, ?, ?)',
            (category_id, image_url.strip(), title.strip(), description.strip())
        )
        await db.commit()
        return cursor.lastrowid


async def update_portfolio_item(item_id: int, title: str = '', description: str = '', image_url: str | None = None) -> None:
    """Обновляет элемент портфолио."""
    async with aiosqlite.connect(DB_PATH) as db:
        if image_url is None:
            await db.execute(
                'UPDATE portfolio_items SET title = ?, description = ? WHERE id = ?',
                (title.strip(), description.strip(), item_id)
            )
        else:
            await db.execute(
                'UPDATE portfolio_items SET title = ?, description = ?, image_url = ? WHERE id = ?',
                (title.strip(), description.strip(), image_url.strip(), item_id)
            )
        await db.commit()


async def delete_portfolio_item(item_id: int) -> None:
    """Удаляет элемент портфолио."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('DELETE FROM portfolio_items WHERE id = ?', (item_id,))
        await db.commit()


# ==================== Каталог эскизов ====================

async def get_sketch_categories() -> List[Tuple[int, str, int]]:
    """Возвращает все категории эскизов."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT id, name, display_order FROM sketch_categories ORDER BY display_order'
        )
        rows = await cursor.fetchall()
        return [(int(row[0]), row[1], int(row[2])) for row in rows]


async def get_sketch_items_by_category(category_id: int) -> List[Tuple[int, int, str, str, str, str, str]]:
    """Возвращает все эскизы для категории."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT id, category_id, image_url, title, description, price, created_at FROM sketch_items WHERE category_id = ? ORDER BY created_at DESC',
            (category_id,)
        )
        rows = await cursor.fetchall()
        return [(int(row[0]), int(row[1]), row[2], row[3], row[4], row[5], row[6]) for row in rows]


async def get_all_sketch_items() -> List[Tuple[int, int, str, str, str, str, str]]:
    """Возвращает все эскизы."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT id, category_id, image_url, title, description, price, created_at FROM sketch_items ORDER BY category_id, created_at DESC'
        )
        rows = await cursor.fetchall()
        return [(int(row[0]), int(row[1]), row[2], row[3], row[4], row[5], row[6]) for row in rows]


async def add_sketch_item(category_id: int, image_url: str, title: str = '', description: str = '', price: str = '') -> int:
    """Добавляет новый эскиз и возвращает его ID."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'INSERT INTO sketch_items (category_id, image_url, title, description, price) VALUES (?, ?, ?, ?, ?)',
            (category_id, image_url.strip(), title.strip(), description.strip(), price.strip())
        )
        await db.commit()
        return cursor.lastrowid


async def update_sketch_item(item_id: int, title: str = '', description: str = '', price: str = '', image_url: str | None = None) -> None:
    """Обновляет эскиз."""
    async with aiosqlite.connect(DB_PATH) as db:
        if image_url is None:
            await db.execute(
                'UPDATE sketch_items SET title = ?, description = ?, price = ? WHERE id = ?',
                (title.strip(), description.strip(), price.strip(), item_id)
            )
        else:
            await db.execute(
                'UPDATE sketch_items SET title = ?, description = ?, price = ?, image_url = ? WHERE id = ?',
                (title.strip(), description.strip(), price.strip(), image_url.strip(), item_id)
            )
        await db.commit()


async def delete_sketch_item(item_id: int) -> None:
    """Удаляет эскиз."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('DELETE FROM sketch_items WHERE id = ?', (item_id,))
        await db.commit()


# ==================== Слайдер (Gallery) ====================

async def get_gallery_slides() -> List[Tuple[int, str, str, int, str]]:
    """Возвращает все слайды галереи."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'SELECT id, image_url, title, display_order, created_at FROM gallery_slides ORDER BY display_order, id'
        )
        rows = await cursor.fetchall()
        return [(int(row[0]), row[1], row[2], int(row[3]), row[4]) for row in rows]


async def add_gallery_slide(image_url: str, title: str = '', display_order: int = 0) -> int:
    """Добавляет новый слайд в галерею и возвращает его ID."""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            'INSERT INTO gallery_slides (image_url, title, display_order) VALUES (?, ?, ?)',
            (image_url.strip(), title.strip(), display_order)
        )
        await db.commit()
        return cursor.lastrowid


async def update_gallery_slide(slide_id: int, title: str = '', image_url: str | None = None, display_order: int | None = None) -> None:
    """Обновляет слайд галереи."""
    async with aiosqlite.connect(DB_PATH) as db:
        if image_url is None and display_order is None:
            await db.execute(
                'UPDATE gallery_slides SET title = ? WHERE id = ?',
                (title.strip(), slide_id)
            )
        elif display_order is None:
            await db.execute(
                'UPDATE gallery_slides SET title = ?, image_url = ? WHERE id = ?',
                (title.strip(), image_url.strip(), slide_id)
            )
        elif image_url is None:
            await db.execute(
                'UPDATE gallery_slides SET title = ?, display_order = ? WHERE id = ?',
                (title.strip(), display_order, slide_id)
            )
        else:
            await db.execute(
                'UPDATE gallery_slides SET title = ?, image_url = ?, display_order = ? WHERE id = ?',
                (title.strip(), image_url.strip(), display_order, slide_id)
            )
        await db.commit()


async def delete_gallery_slide(slide_id: int) -> None:
    """Удаляет слайд из галереи."""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('DELETE FROM gallery_slides WHERE id = ?', (slide_id,))
        await db.commit()


async def reorder_gallery_slides(slide_id: int, direction: str) -> None:
    """Меняет порядок слайда (вверх или вниз)."""
    async with aiosqlite.connect(DB_PATH) as db:
        # Получаем текущий порядок слайда
        cursor = await db.execute('SELECT display_order FROM gallery_slides WHERE id = ?', (slide_id,))
        row = await cursor.fetchone()
        if not row:
            return
        
        current_order = row[0]
        
        if direction == 'up':
            # Найдём слайд с меньшим порядком и поменяем местами
            cursor = await db.execute(
                'SELECT id, display_order FROM gallery_slides WHERE display_order < ? ORDER BY display_order DESC LIMIT 1',
                (current_order,)
            )
            other = await cursor.fetchone()
            if other:
                other_id, other_order = other
                await db.execute('UPDATE gallery_slides SET display_order = ? WHERE id = ?', (other_order, slide_id))
                await db.execute('UPDATE gallery_slides SET display_order = ? WHERE id = ?', (current_order, other_id))
        
        elif direction == 'down':
            # Найдём слайд с большим порядком и поменяем местами
            cursor = await db.execute(
                'SELECT id, display_order FROM gallery_slides WHERE display_order > ? ORDER BY display_order ASC LIMIT 1',
                (current_order,)
            )
            other = await cursor.fetchone()
            if other:
                other_id, other_order = other
                await db.execute('UPDATE gallery_slides SET display_order = ? WHERE id = ?', (other_order, slide_id))
                await db.execute('UPDATE gallery_slides SET display_order = ? WHERE id = ?', (current_order, other_id))
        
        await db.commit()
