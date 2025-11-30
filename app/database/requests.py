# app/database/requests.py
import logging

# Імітація бази даних (для демонстрації)
# У реальному проекті тут буде підключення до БД (sqlite3, SQLAlchemy...)
_USERS = {} 
_CATEGORIES = { 
    1: 'Цукерки',
    2: 'Шоколад',
    3: 'Печиво',
    4: 'Торти'
}
_ITEMS = { # (ID, NAME, CATEGORY_ID)
    (101, 'Київ Вечірній', 1),
    (102, 'Mont Blanc', 1),
    (201, 'Екстра-чорний 85%', 2),
    (202, 'Молочний з цілим лісовим горіхом', 2),
    (301, 'До кави', 3),
    (401, 'Київський Торт', 4)
}

# 1. Реєстрація користувача
async def set_user(user_id: int):
    if user_id not in _USERS:
        _USERS[user_id] = {'status': 'active'}
        logging.info(f"New user registered: {user_id}")
        return True
    return False

# 2. Отримання категорій
async def get_categories():
    return list(_CATEGORIES.items())

# 3. Отримання товарів за категорією
async def get_items_by_category(category_id: int):
    # Фільтрація товарів за ID категорії
    result = [(item_id, item_name) for item_id, item_name, cat_id in _ITEMS if cat_id == category_id]
    return result

# 4. (Додатково) Оновлення статусу замовлення після оплати
async def update_order_status(payload: str, status: str):
    logging.info(f"Order {payload} status updated to: {status}")
    # Тут був би SQL-запит: UPDATE orders SET status = 'paid' WHERE payload = '...'
    pass