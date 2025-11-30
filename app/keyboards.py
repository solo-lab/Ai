from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardRemove
from aiogram.utils.keyboard import InlineKeyboardBuilder
import app.database.requests as rq

# Головне меню (ReplyKeyboard)
main = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text='Каталог')],
    [KeyboardButton(text='Корзина'), KeyboardButton(text='Оформити замовлення')],
    [KeyboardButton(text='/help'), KeyboardButton(text='/info')]
], resize_keyboard=True, input_field_placeholder='Оберіть дію...')

# Клавіатура для запиту контакту
request_contact_kb = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text='Надати контакт', request_contact=True)]
], resize_keyboard=True, one_time_keyboard=True)

# Функція для динамічного створення Inline-клавіатури категорій
async def categories():
    categories_kb = InlineKeyboardBuilder()
    
    # Припускаємо, що get_categories() повертає список (id, name)
    categories_data = await rq.get_categories() 
    
    for category_id, category_name in categories_data:
        categories_kb.add(InlineKeyboardButton(text=category_name, callback_data=f'category_{category_id}'))
        
    return categories_kb.adjust(2).as_markup() # Розміщення по 2 кнопки в ряд

# Функція для динамічного створення Inline-клавіатури товарів
async def items_in_category(category_id: int):
    items_kb = InlineKeyboardBuilder()
    
    # Припускаємо, що get_items_by_category() повертає список (id, name)
    items_data = await rq.get_items_by_category(category_id) 
    
    for item_id, item_name in items_data:
        items_kb.add(InlineKeyboardButton(text=item_name, callback_data=f'item_{item_id}'))
        
    # Додаємо кнопку "Назад"
    items_kb.row(InlineKeyboardButton(text='⬅️ Назад до категорій', callback_data='catalog_back'))
        
    return items_kb.adjust(2).as_markup()