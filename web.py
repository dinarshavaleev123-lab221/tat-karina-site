import asyncio
import os
import time
from pathlib import Path
from urllib.parse import urlparse
from flask import Flask, render_template, request, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from config import PORTFOLIO_URL, CONTACT_URL, SECRET_KEY, SITE_ADMIN_PASSWORD
from database import (
    init_db,
    get_promotions,
    get_points,
    create_site_user,
    get_site_user_by_username_or_email,
    get_site_user_by_id,
    get_site_users,
    add_site_points,
    update_site_user_points,
    delete_site_user,
    add_promotion,
    update_promotion,
    delete_promotion,
    get_site_settings,
    set_site_setting,
    get_portfolio_categories,
    get_portfolio_items_by_category,
    get_all_portfolio_items,
    add_portfolio_item,
    update_portfolio_item,
    delete_portfolio_item,
)

BASE_DIR = Path(__file__).parent
UPLOAD_FOLDER = BASE_DIR / 'static' / 'uploads'
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.secret_key = SECRET_KEY


def run_async(coro):
    return asyncio.run(coro)


def is_image_url(value: str) -> bool:
    if not value:
        return False
    if value.startswith('/static/'):
        return True
    parsed = urlparse(value)
    return parsed.scheme in {'http', 'https'} and bool(parsed.netloc)


def current_site_user():
    user_id = session.get('site_user_id')
    if not user_id:
        return None
    return run_async(get_site_user_by_id(user_id))


def is_admin():
    return session.get('is_admin', False)


DEFAULT_SITE_SETTINGS = {
    'site_brand': 'Kar Tattoo',
    'hero_eyebrow': 'Дизайн и тату в одном сайте',
    'hero_title': 'Создаем стильные страницы и акции, которые продают',
    'hero_subtitle': 'Карточки акций, регистрация, профиль и админка — теперь в одном тёмном брендовом оформлении.',
    'hero_primary_label': 'Смотреть акции',
    'hero_secondary_label': 'Регистрация',
    'about_heading': 'Мы делаем интерфейсы, которые выглядят дорого и работают просто',
    'about_description': 'Минималистичный крепкий дизайн с акцентом на тексте и визуальных фокусах.',
    'footer_text': 'Kar Tattoo — сайт-поддержка телеграм-бота.',
    'portfolio_url': PORTFOLIO_URL,
    'contact_url': CONTACT_URL,
}


def get_site_setting_value(settings: dict, key: str) -> str:
    return settings.get(key) or DEFAULT_SITE_SETTINGS.get(key, '')


@app.context_processor
def inject_site_settings():
    settings = run_async(get_site_settings())
    return {
        'site_brand': get_site_setting_value(settings, 'site_brand'),
        'hero_eyebrow': get_site_setting_value(settings, 'hero_eyebrow'),
        'hero_title': get_site_setting_value(settings, 'hero_title'),
        'hero_subtitle': get_site_setting_value(settings, 'hero_subtitle'),
        'hero_primary_label': get_site_setting_value(settings, 'hero_primary_label'),
        'hero_secondary_label': get_site_setting_value(settings, 'hero_secondary_label'),
        'about_heading': get_site_setting_value(settings, 'about_heading'),
        'about_description': get_site_setting_value(settings, 'about_description'),
        'footer_text': get_site_setting_value(settings, 'footer_text'),
        'portfolio_url': get_site_setting_value(settings, 'portfolio_url'),
        'contact_url': get_site_setting_value(settings, 'contact_url'),
    }


@app.route('/')
def index():
    promotions = run_async(get_promotions())
    return render_template('index.html', promotions=promotions, is_image_url=is_image_url)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        password_confirm = request.form.get('password_confirm', '').strip()

        if not username or not email or not password:
            flash('Заполните все поля.')
        elif password != password_confirm:
            flash('Пароли не совпадают.')
        else:
            existing = run_async(get_site_user_by_username_or_email(username))
            if existing and existing['username'] == username:
                flash('Пользователь с таким именем уже существует.')
            else:
                existing = run_async(get_site_user_by_username_or_email(email))
                if existing and existing['email'] == email:
                    flash('Пользователь с таким email уже зарегистрирован.')
                else:
                    password_hash = generate_password_hash(password)
                    user_id = run_async(create_site_user(username, email, password_hash))
                    session['site_user_id'] = user_id
                    flash('Регистрация прошла успешно. Добро пожаловать!')
                    return redirect(url_for('profile'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identifier = request.form.get('identifier', '').strip()
        password = request.form.get('password', '').strip()
        user = run_async(get_site_user_by_username_or_email(identifier))
        if not user or not check_password_hash(user['password_hash'], password):
            flash('Неверный логин или пароль.')
        else:
            session['site_user_id'] = user['id']
            flash('Вы успешно вошли в систему.')
            return redirect(url_for('profile'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('site_user_id', None)
    session.pop('is_admin', None)
    flash('Вы вышли из системы.')
    return redirect(url_for('index'))


@app.route('/profile')
def profile():
    user = current_site_user()
    if not user:
        return redirect(url_for('login'))

    return render_template('profile.html', user=user)


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        password = request.form.get('password', '').strip()
        if password == SITE_ADMIN_PASSWORD:
            session['is_admin'] = True
            flash('Вход в админку выполнен.')
            return redirect(url_for('admin_panel'))
        flash('Неверный пароль администратора.')
    return render_template('admin_login.html')


@app.route('/admin')
def admin_panel():
    if not is_admin():
        return redirect(url_for('admin_login'))

    users = run_async(get_site_users())
    promotions = run_async(get_promotions())
    return render_template('admin_panel.html', users=users, promotions=promotions)


@app.route('/admin/promotions', methods=['GET', 'POST'])
def admin_promotions():
    if not is_admin():
        return redirect(url_for('admin_login'))

    promotions = run_async(get_promotions())
    if request.method == 'POST':
        action = request.form.get('action')
        upload_file = request.files.get('image_file')
        uploaded_path = ''
        if upload_file and upload_file.filename:
            filename = secure_filename(upload_file.filename)
            timestamp = int(time.time())
            saved_name = f"{timestamp}_{filename}"
            save_path = UPLOAD_FOLDER / saved_name
            upload_file.save(save_path)
            uploaded_path = f"/static/uploads/{saved_name}"

        if action == 'add_promo':
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            image_url = request.form.get('image_url', '').strip()
            if uploaded_path:
                image_url = uploaded_path
            if not title or not description:
                flash('Название и описание акции обязательны.')
            else:
                run_async(add_promotion(title, description, image_url))
                flash('Акция добавлена.')
                return redirect(url_for('admin_promotions'))
        elif action == 'update_promo':
            promo_id = request.form.get('promo_id')
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            image_url = request.form.get('image_url', '').strip()
            if promo_id and promo_id.isdigit():
                promo_id_int = int(promo_id)
                current_promo = next((p for p in promotions if p[0] == promo_id_int), None)
                if current_promo and not image_url and not uploaded_path:
                    image_url = current_promo[3]
                if uploaded_path:
                    image_url = uploaded_path
                if not title or not description:
                    flash('Название и описание акции обязательны.')
                else:
                    run_async(update_promotion(promo_id_int, title, description, image_url))
                    flash('Акция обновлена.')
                    return redirect(url_for('admin_promotions'))
        elif action == 'delete_promo':
            promo_id = request.form.get('promo_id')
            if promo_id and promo_id.isdigit():
                run_async(delete_promotion(int(promo_id)))
                flash('Акция удалена.')
                return redirect(url_for('admin_promotions'))

    return render_template('admin_promotions.html', promotions=promotions, is_image_url=is_image_url)


@app.route('/admin/users', methods=['GET', 'POST'])
def admin_users():
    if not is_admin():
        return redirect(url_for('admin_login'))

    users = run_async(get_site_users())
    if request.method == 'POST':
        action = request.form.get('action')
        user_id = request.form.get('user_id')
        if user_id and user_id.isdigit():
            user_id = int(user_id)
            if action == 'update_points':
                points = request.form.get('points')
                if points and points.isdigit():
                    run_async(update_site_user_points(user_id, int(points)))
                    flash('Баллы пользователя обновлены.')
                    return redirect(url_for('admin_users'))
                flash('Баллы должны быть числом.')
            elif action == 'delete_user':
                run_async(delete_site_user(user_id))
                flash('Пользователь удалён.')
                return redirect(url_for('admin_users'))

    return render_template('admin_users.html', users=users)


@app.route('/admin/settings', methods=['GET', 'POST'])
def admin_settings():
    if not is_admin():
        return redirect(url_for('admin_login'))

    settings = run_async(get_site_settings())
    if request.method == 'POST':
        keys = [
            'site_brand',
            'hero_eyebrow',
            'hero_title',
            'hero_subtitle',
            'hero_primary_label',
            'hero_secondary_label',
            'about_heading',
            'about_description',
            'footer_text',
            'portfolio_url',
            'contact_url',
        ]
        for key in keys:
            value = request.form.get(key, '').strip()
            if value:
                run_async(set_site_setting(key, value))
        flash('Настройки сайта сохранены.')
        return redirect(url_for('admin_settings'))

    return render_template('admin_settings.html', settings=settings)


@app.route('/portfolio')
def portfolio():
    categories = run_async(get_portfolio_categories())
    portfolio_data = {}
    for cat_id, cat_name, _ in categories:
        items = run_async(get_portfolio_items_by_category(cat_id))
        portfolio_data[cat_name] = items
    return render_template('portfolio.html', portfolio_data=portfolio_data, is_image_url=is_image_url)


@app.route('/admin/portfolio', methods=['GET', 'POST'])
def admin_portfolio():
    if not is_admin():
        return redirect(url_for('admin_login'))

    categories = run_async(get_portfolio_categories())
    all_items = run_async(get_all_portfolio_items())
    
    if request.method == 'POST':
        action = request.form.get('action')
        upload_file = request.files.get('image_file')
        uploaded_path = ''
        
        if upload_file and upload_file.filename:
            filename = secure_filename(upload_file.filename)
            timestamp = int(time.time())
            saved_name = f"{timestamp}_{filename}"
            save_path = UPLOAD_FOLDER / saved_name
            upload_file.save(save_path)
            uploaded_path = f"/static/uploads/{saved_name}"

        if action == 'add_item':
            category_id = request.form.get('category_id')
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            image_url = request.form.get('image_url', '').strip()
            
            if uploaded_path:
                image_url = uploaded_path
            
            if not category_id or not category_id.isdigit():
                flash('Выберите категорию.')
            elif not image_url:
                flash('Загрузите фото или вставьте ссылку.')
            else:
                run_async(add_portfolio_item(int(category_id), image_url, title, description))
                flash('Фото добавлено в портфолио.')
                return redirect(url_for('admin_portfolio'))

        elif action == 'update_item':
            item_id = request.form.get('item_id')
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            image_url = request.form.get('image_url', '').strip()
            
            if item_id and item_id.isdigit():
                item_id_int = int(item_id)
                current_item = next((i for i in all_items if i[0] == item_id_int), None)
                
                if current_item and not image_url and not uploaded_path:
                    image_url = current_item[2]
                if uploaded_path:
                    image_url = uploaded_path
                
                run_async(update_portfolio_item(item_id_int, title, description, image_url if image_url else None))
                flash('Фото обновлено.')
                return redirect(url_for('admin_portfolio'))

        elif action == 'delete_item':
            item_id = request.form.get('item_id')
            if item_id and item_id.isdigit():
                run_async(delete_portfolio_item(int(item_id)))
                flash('Фото удалено из портфолио.')
                return redirect(url_for('admin_portfolio'))

    # Подготовка данных для отображения
    portfolio_data = {}
    for cat_id, cat_name, _ in categories:
        items = run_async(get_portfolio_items_by_category(cat_id))
        portfolio_data[cat_name] = items
    
    return render_template('admin_portfolio.html', categories=categories, portfolio_data=portfolio_data, is_image_url=is_image_url)


@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/promotions')
def promotions():
    promotions_list = run_async(get_promotions())
    return render_template('promotions.html', promotions=promotions_list, is_image_url=is_image_url)


@app.route('/tattoo-styles')
def tattoo_styles():
    styles = [
        ('Минимализм', 'Идеально для тонких и аккуратных татуировок.'),
        ('Реализм', 'Детальные изображения, портреты, природные сцены.'),
        ('Нео-традишнл', 'Яркие цвета и четкие контуры в современной интерпретации.'),
        ('Графика', 'Черно-белые и контрастные композиции в стиле рисунка.'),
        ('Трузел', 'Мощные черные линии и плотные заливки.'),
        ('Портреты', 'Реалистичные лица и эмоциональные образы.'),
        ('Мини-тату', 'Маленькие татуировки для первой работы или скрытых мест.'),
    ]
    return render_template('tattoo_styles.html', styles=styles)


@app.route('/points', methods=['GET', 'POST'])
def points():
    user_id = ''
    points_value = None
    error = None

    if request.method == 'POST':
        user_id = request.form.get('user_id', '').strip()
        if not user_id:
            error = 'Введите числовой Telegram user_id.'
        elif not user_id.isdigit():
            error = 'user_id должен содержать только цифры.'
        else:
            points_value = run_async(get_points(int(user_id)))

    return render_template('points.html', user_id=user_id, points=points_value, error=error)


if __name__ == '__main__':
    asyncio.run(init_db())
    app.run(host='0.0.0.0', port=5000, debug=True)
