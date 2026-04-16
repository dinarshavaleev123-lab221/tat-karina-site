import asyncio
import os
import time
import re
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
    get_sketch_categories,
    get_sketch_items_by_category,
    get_all_sketch_items,
    add_sketch_item,
    update_sketch_item,
    delete_sketch_item,
    get_gallery_slides,
    add_gallery_slide,
    update_gallery_slide,
    delete_gallery_slide,
    reorder_gallery_slides,
)

BASE_DIR = Path(__file__).parent
UPLOAD_FOLDER = BASE_DIR / 'static' / 'uploads'
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Кеширование статических файлов
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 31536000  # 1 год для статических файлов
app.config['TEMPLATES_AUTO_RELOAD'] = True

# Кеш для данных сайта
_cache = {
    'site_settings': None,
    'cache_time': 0
}
CACHE_DURATION = 3600  # 1 час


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


def is_valid_email(email: str) -> bool:
    """Проверяет валидность email адреса"""
    if not email or len(email) > 254:
        return False
    # Регулярное выражение для проверки email
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


DEFAULT_SITE_SETTINGS = {
    'site_brand': 'Kar Tattoo',
    'hero_eyebrow': 'Профессиональные татуировки',
    'hero_title': 'Твоя идея, наш опыт, её вечность',
    'hero_subtitle': 'Каждая татуировка — это история, которая останется с тобой навсегда. Смотри портфолио, собирай баллы и делись своим видением с нами.',
    'hero_primary_label': 'Смотреть работы',
    'hero_secondary_label': 'Присоединиться',
    'about_heading': 'Татуировки, которые живут вечно',
    'about_description': 'Мастерство и творчество в каждой линии. Мы создаём работы, которые становятся частью твоей истории.',
    'footer_text': 'Kar Tattoo — сайт-поддержка телеграм-бота.',
    'portfolio_url': PORTFOLIO_URL,
    'contact_url': CONTACT_URL,
    'about_me_text': '''<h2>👋 Привет! Я Карина</h2>
<p>Я работаю тату-мастером с августа 2024 года, и каждая работа — это для меня возможность оставить уникальный отпечаток творчества в жизни моих клиентов.</p>

<h3>🎨 Моя философия</h3>
<p>Я хочу внести в этот мир больше искусства и подчеркнуть индивидуальность каждого клиента. Я люблю работать с каждым человеком и помогаю им перевести их идеи на кожу, создавая что-то по-настоящему особенное и удивительное.</p>

<h3>💫 Как я работаю</h3>
<p>Если вы хотите сделать татуировку — я с радостью помогу вам! Давайте вместе создавать что-то прекрасное!</p>

<h3>✨ Что я предоставляю</h3>
<ul>
  <li><strong>Стерильность</strong> — все материалы при вас вскрываются и выбрасываются</li>
  <li>Работаю с <strong>большими эскизами</strong></li>
  <li><strong>Миниатюра</strong></li>
  <li><strong>Цветные</strong> работы</li>
  <li>Перекрытие <strong>шрамов и старых тату</strong></li>
  <li><strong>Коррекция</strong> существующих работ</li>
  <li><strong>Сопровождение на всех этапах</strong></li>
  <li>Создаю <strong>хорошую, дружескую атмосферу</strong></li>
</ul>

<p style="margin-top: 2rem; color: #00d4ff; font-weight: bold; text-align: center;">С нетерпением жду встречи с вами! ✌️</p>''',
}


def get_site_setting_value(settings: dict, key: str) -> str:
    return settings.get(key) or DEFAULT_SITE_SETTINGS.get(key, '')


def get_cached_site_settings():
    """Получает настройки сайта с кешированием"""
    global _cache
    current_time = time.time()
    
    if _cache['site_settings'] is None or (current_time - _cache['cache_time'] > CACHE_DURATION):
        _cache['site_settings'] = run_async(get_site_settings())
        _cache['cache_time'] = current_time
    
    return _cache['site_settings']


@app.context_processor
def inject_site_settings():
    settings = get_cached_site_settings()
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
    gallery_slides = run_async(get_gallery_slides())
    return render_template('index.html', promotions=promotions, gallery_slides=gallery_slides, is_image_url=is_image_url)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        password_confirm = request.form.get('password_confirm', '').strip()

        # Проверка на пустые поля
        if not username or not email or not password:
            flash('Заполните все поля.')
        # Проверка валидности email
        elif not is_valid_email(email):
            flash('Введите корректный email адрес (например: name@example.com).')
        # Проверка длины username
        elif len(username) < 3:
            flash('Имя пользователя должно быть не менее 3 символов.')
        elif len(username) > 50:
            flash('Имя пользователя не должно превышать 50 символов.')
        # Проверка длины пароля
        elif len(password) < 6:
            flash('Пароль должен быть не менее 6 символов.')
        # Проверка совпадения паролей
        elif password != password_confirm:
            flash('Пароли не совпадают.')
        else:
            # Проверка username на уникальность
            existing = run_async(get_site_user_by_username_or_email(username))
            if existing and existing['username'] == username:
                flash('Пользователь с таким именем уже существует.')
            else:
                # Проверка email на уникальность
                existing = run_async(get_site_user_by_username_or_email(email))
                if existing and existing['email'] == email:
                    flash('Этот email уже зарегистрирован в системе. Используйте другой email или восстановите пароль.')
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
    # Перенаправляем на каталог (он теперь "Моё портфолио")
    return redirect(url_for('catalog'))


@app.route('/admin/portfolio', methods=['GET', 'POST'])
def admin_portfolio():
    if not is_admin():
        return redirect(url_for('admin_login'))

    categories = run_async(get_portfolio_categories())
    all_items = run_async(get_all_portfolio_items())
    
    if request.method == 'POST':
        action = request.form.get('action')
        upload_files = request.files.getlist('image_file')
        uploaded_paths = []
        
        # Обрабатываем массовую загрузку
        for upload_file in upload_files:
            if upload_file and upload_file.filename:
                filename = secure_filename(upload_file.filename)
                timestamp = int(time.time() * 1000)  # миллисекунды для уникальности
                saved_name = f"{timestamp}_{filename}"
                save_path = UPLOAD_FOLDER / saved_name
                upload_file.save(save_path)
                uploaded_paths.append(f"/static/uploads/{saved_name}")

        if action == 'add_item':
            category_id = request.form.get('category_id')
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            image_url = request.form.get('image_url', '').strip()
            
            # Если загружены файлы, добавляем каждый
            if uploaded_paths:
                if not category_id or not category_id.isdigit():
                    flash('Выберите категорию.')
                else:
                    for path in uploaded_paths:
                        run_async(add_portfolio_item(int(category_id), path, title, description))
                    flash(f'✅ Добавлено {len(uploaded_paths)} фото в портфолио.')
                    return redirect(url_for('admin_portfolio'))
            elif image_url:
                if not category_id or not category_id.isdigit():
                    flash('Выберите категорию.')
                else:
                    run_async(add_portfolio_item(int(category_id), image_url, title, description))
                    flash('Фото добавлено в портфолио.')
                    return redirect(url_for('admin_portfolio'))
            else:
                flash('Загрузите фото или вставьте ссылку.')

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


@app.route('/catalog')
def catalog():
    categories = run_async(get_sketch_categories())
    catalog_data = {}
    for cat_id, cat_name, _ in categories:
        items = run_async(get_sketch_items_by_category(cat_id))
        catalog_data[cat_name] = items
    return render_template('catalog.html', catalog_data=catalog_data, is_image_url=is_image_url)


@app.route('/admin/catalog', methods=['GET', 'POST'])
def admin_catalog():
    if not is_admin():
        return redirect(url_for('admin_login'))

    categories = run_async(get_sketch_categories())
    all_items = run_async(get_all_sketch_items())
    
    if request.method == 'POST':
        action = request.form.get('action')
        upload_files = request.files.getlist('image_file')
        uploaded_paths = []
        
        # Обрабатываем массовую загрузку
        for upload_file in upload_files:
            if upload_file and upload_file.filename:
                filename = secure_filename(upload_file.filename)
                timestamp = int(time.time() * 1000)  # миллисекунды для уникальности
                saved_name = f"{timestamp}_{filename}"
                save_path = UPLOAD_FOLDER / saved_name
                upload_file.save(save_path)
                uploaded_paths.append(f"/static/uploads/{saved_name}")

        if action == 'add_item':
            category_id = request.form.get('category_id')
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            price = request.form.get('price', '').strip()
            image_url = request.form.get('image_url', '').strip()
            
            # Если загружены файлы, добавляем каждый
            if uploaded_paths:
                if not category_id or not category_id.isdigit():
                    flash('Выберите категорию.')
                else:
                    for path in uploaded_paths:
                        run_async(add_sketch_item(int(category_id), path, title, description, price))
                    flash(f'✅ Добавлено {len(uploaded_paths)} эскизов в каталог.')
                    return redirect(url_for('admin_catalog'))
            elif image_url:
                if not category_id or not category_id.isdigit():
                    flash('Выберите категорию.')
                else:
                    run_async(add_sketch_item(int(category_id), image_url, title, description, price))
                    flash('Эскиз добавлен в каталог.')
                    return redirect(url_for('admin_catalog'))
            else:
                flash('Загрузите фото или вставьте ссылку.')

        elif action == 'update_item':
            item_id = request.form.get('item_id')
            title = request.form.get('title', '').strip()
            description = request.form.get('description', '').strip()
            price = request.form.get('price', '').strip()
            image_url = request.form.get('image_url', '').strip()
            
            if item_id and item_id.isdigit():
                item_id_int = int(item_id)
                current_item = next((i for i in all_items if i[0] == item_id_int), None)
                
                if current_item and not image_url and not uploaded_path:
                    image_url = current_item[2]
                if uploaded_path:
                    image_url = uploaded_path
                
                run_async(update_sketch_item(item_id_int, title, description, price, image_url if image_url else None))
                flash('Эскиз обновлен.')
                return redirect(url_for('admin_catalog'))

        elif action == 'delete_item':
            item_id = request.form.get('item_id')
            if item_id and item_id.isdigit():
                run_async(delete_sketch_item(int(item_id)))
                flash('Эскиз удален из каталога.')
                return redirect(url_for('admin_catalog'))

    # Подготовка данных для отображения
    catalog_data = {}
    for cat_id, cat_name, _ in categories:
        items = run_async(get_sketch_items_by_category(cat_id))
        catalog_data[cat_name] = items
    
    return render_template('admin_catalog.html', categories=categories, catalog_data=catalog_data, is_image_url=is_image_url)


@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/promotions')
def promotions():
    promotions_list = run_async(get_promotions())
    return render_template('promotions.html', promotions=promotions_list, is_image_url=is_image_url)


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


@app.route('/aftercare')
def aftercare():
    settings = run_async(get_site_settings())
    aftercare_text = settings.get('aftercare_text', '')
    if not aftercare_text:
        aftercare_text = '''<h2>Рекомендации по уходу за татуировкой</h2>

<h3>Первые дни (1-3 дня):</h3>
<ul>
<li>Не снимайте повязку первые 2-3 часа</li>
<li>Промойте татуировку теплой водой с мылом</li>
<li>Промокните мягким полотенцем</li>
<li>Нанесите тонкий слой антисептической мази</li>
<li>Не закрывайте повязкой, дайте дышать</li>
</ul>

<h3>Первая неделя:</h3>
<ul>
<li>Мойте татуировку 2-3 раза в день теплой водой</li>
<li>Используйте антисептическую мазь</li>
<li>Избегайте прямых солнечных лучей</li>
<li>Не посещайте бассейн и сауну</li>
<li>Не носите тесную одежду над татуировкой</li>
</ul>

<h3>Первый месяц:</h3>
<ul>
<li>Продолжайте регулярный уход</li>
<li>Используйте солнцезащитный крем (SPF 50+)</li>
<li>Не царапайте и не трите татуировку</li>
<li>Избегайте морской воды и хлора</li>
<li>Носите только чистую одежду</li>
</ul>

<h3>Что можно:</h3>
<ul>
<li>Мягко умываться водой с мылом</li>
<li>Использовать специальные мази для татуировок</li>
<li>Легко касаться чистыми руками</li>
<li>Выходить на улицу с защитой от солнца</li>
</ul>

<h3>Что нельзя:</h3>
<ul>
<li>Ни в коем случае не срывайте корочки</li>
<li>Не мочите в ванне/бассейне первую неделю</li>
<li>Не загорайте на татуировке</li>
<li>Не наносите йод, зеленку и спирт</li>
<li>Не посещайте спортзал первые 2 недели</li>
</ul>

<p><strong>При появлении кровотечения, сильного отека или инфекции обратитесь к врачу!</strong></p>'''
    return render_template('aftercare.html', aftercare_text=aftercare_text)


@app.route('/about')
def about():
    settings = run_async(get_site_settings())
    about_text = settings.get('about_me_text', '')
    if not about_text:
        about_text = DEFAULT_SITE_SETTINGS.get('about_me_text', '<h2>Информация обо мне</h2><p>Информация на данный момент не заполнена. Вернитесь позже!</p>')
    return render_template('about.html', about_text=about_text)


@app.route('/admin/aftercare', methods=['GET', 'POST'])
def admin_aftercare():
    if not is_admin():
        return redirect(url_for('admin_login'))

    settings = run_async(get_site_settings())
    aftercare_text = settings.get('aftercare_text', '')
    
    if request.method == 'POST':
        aftercare_text = request.form.get('aftercare_text', '').strip()
        if aftercare_text:
            run_async(set_site_setting('aftercare_text', aftercare_text))
            flash('Памятка о заживлении обновлена.')
            return redirect(url_for('admin_aftercare'))
        else:
            flash('Текст памятки не должен быть пустым.')

    return render_template('admin_aftercare.html', aftercare_text=aftercare_text)


@app.route('/admin/about', methods=['GET', 'POST'])
def admin_about():
    if not is_admin():
        return redirect(url_for('admin_login'))

    settings = run_async(get_site_settings())
    about_text = settings.get('about_me_text', '')
    
    if request.method == 'POST':
        about_text = request.form.get('about_me_text', '').strip()
        if about_text:
            run_async(set_site_setting('about_me_text', about_text))
            flash('Информация обо мне обновлена.')
            return redirect(url_for('admin_about'))
        else:
            flash('Текст информации не должен быть пустым.')

    return render_template('admin_about.html', about_text=about_text)


@app.route('/model-sketches')
def model_sketches():
    settings = run_async(get_site_settings())
    model_sketches_text = settings.get('model_sketches_text', '')
    if not model_sketches_text:
        model_sketches_text = '<h2>Модельные эскизы</h2><p>Информация на данный момент не заполнена. Вернитесь позже!</p>'
    return render_template('model_sketches.html', model_sketches_text=model_sketches_text)


@app.route('/admin/model-sketches', methods=['GET', 'POST'])
def admin_model_sketches():
    if not is_admin():
        return redirect(url_for('admin_login'))

    settings = run_async(get_site_settings())
    model_sketches_text = settings.get('model_sketches_text', '')
    
    if request.method == 'POST':
        model_sketches_text = request.form.get('model_sketches_text', '').strip()
        if model_sketches_text:
            run_async(set_site_setting('model_sketches_text', model_sketches_text))
            flash('Модельные эскизы обновлены.')
            return redirect(url_for('admin_model_sketches'))
        else:
            flash('Текст не должен быть пустым.')

    return render_template('admin_model_sketches.html', model_sketches_text=model_sketches_text)


# ==================== Галерея (Gallery Slider) ====================

@app.route('/admin/gallery', methods=['GET', 'POST'])
def admin_gallery():
    if not is_admin():
        return redirect(url_for('admin_login'))

    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'reorder':
            slide_id = int(request.form.get('slide_id'))
            direction = request.form.get('direction')  # 'up' или 'down'
            run_async(reorder_gallery_slides(slide_id, direction))
            return redirect(url_for('admin_gallery'))
        
        elif action == 'add':
            files = request.files.getlist('images')
            
            # Проверка что выбраны файлы
            if not files or all(f.filename == '' for f in files):
                flash('Выберите хотя бы одно изображение.')
                return redirect(url_for('admin_gallery'))
            
            slides = run_async(get_gallery_slides())
            max_order = max([s[3] for s in slides], default=0)
            
            added_count = 0
            for file in files:
                if file and file.filename:
                    try:
                        # Генерируем уникальное имя с таймстемпом
                        timestamp = int(time.time() * 1000)  # Миллисекунды для уникальности
                        filename = f"{timestamp}_{secure_filename(file.filename)}"
                        file.save(UPLOAD_FOLDER / filename)
                        image_url = f"/static/uploads/{filename}"
                        
                        # Добавляем слайд в БД
                        run_async(add_gallery_slide(image_url, '', max_order + 1))
                        max_order += 1
                        added_count += 1
                    except Exception as e:
                        print(f"Ошибка при загрузке файла {file.filename}: {e}")
                        continue
            
            if added_count > 0:
                flash(f'✅ Добавлено {added_count} слайд(ов).' if added_count > 1 else f'✅ Добавлен 1 слайд.')
            else:
                flash('❌ Ошибка при загрузке файлов.')
            
            return redirect(url_for('admin_gallery'))
        
        elif action == 'update':
            slide_id = int(request.form.get('slide_id'))
            title = request.form.get('title', '').strip()
            file = request.files.get('image')
            
            if file and file.filename:
                filename = f"{int(time.time())}_{secure_filename(file.filename)}"
                file.save(UPLOAD_FOLDER / filename)
                image_url = f"/static/uploads/{filename}"
                run_async(update_gallery_slide(slide_id, title, image_url))
            else:
                run_async(update_gallery_slide(slide_id, title))
            
            flash('Слайд обновлён.')
            return redirect(url_for('admin_gallery'))
        
        elif action == 'delete':
            slide_id = int(request.form.get('slide_id'))
            run_async(delete_gallery_slide(slide_id))
            flash('Слайд удалён.')
            return redirect(url_for('admin_gallery'))

    slides = run_async(get_gallery_slides())
    return render_template('admin_gallery.html', slides=slides)


if __name__ == '__main__':
    asyncio.run(init_db())
    app.run(host='0.0.0.0', port=5000, debug=True)
