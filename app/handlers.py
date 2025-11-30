from aiogram import F, Router
from aiogram.types import Message, CallbackQuery, LabeledPrice, PreCheckoutQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.enums.parse_mode import ParseMode

import app.keyboards as kb
import app.database.requests as rq 

router = Router()

# Модель станів для оформлення замовлення Roshen
class Order(StatesGroup):
    address = State()  # Запит адреси
    name = State()     # Запит імені
    phone = State()    # Запит телефону

@router.message(CommandStart())
async def cmd_start(message: Message):
    # Додавання користувача до БД (якщо його ще немає)
    await rq.set_user(message.from_user.id) 
    
    await message.answer(
        '👋 Вітаю! Я — бот для замовлення солодощів **Roshen**. '
        'Оберіть "Каталог" для перегляду асортименту.',
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.main
    )

@router.message(F.text == 'Каталог')
async def catalog(message: Message):
    # Отримання категорій з БД та відображення Inline-кнопок
    await message.answer(
        '🍬 Виберіть категорію солодощів Roshen:',
        reply_markup=await kb.categories()
    )

# Обробник для натискання на кнопку "Шоколад", "Цукерки" і т.д.
@router.callback_query(F.data.startswith('category_'))
async def view_items(callback: CallbackQuery):
    category_id = int(callback.data.split('_')[1])
    # Отримання товарів категорії з БД та відображення
    await callback.message.edit_text(
        'Список товарів у цій категорії:',
        reply_markup=await kb.items_in_category(category_id)
    )
    await callback.answer()

# --- FSM: Оформлення замовлення ---

@router.message(F.text == 'Оформити замовлення')
async def start_order(message: Message, state: FSMContext):
    # Перехід до першого стану FSM
    await state.set_state(Order.address) 
    await message.answer('📍 Введіть **адресу доставки** (місто, вулиця, № відділення):')

@router.message(Order.address)
async def process_address(message: Message, state: FSMContext):
    await state.update_data(address=message.text)
    await state.set_state(Order.name)
    await message.answer('👤 Вкажіть **ваше імʼя та прізвище**:')

@router.message(Order.name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Order.phone)
    # Запит контакту для зручності
    await message.answer(
        '📞 Надішліть свій **номер телефону** (можна скористатись кнопкою):',
        reply_markup=kb.request_contact_kb
    )

@router.message(Order.phone, F.contact)
async def process_phone_contact(message: Message, state: FSMContext):
    # Обробка контакту, якщо надіслано через кнопку
    phone_number = message.contact.phone_number
    await state.update_data(phone=phone_number)
    
    # Завершення FSM та ініціація платежу
    data = await state.get_data()
    await state.clear()
    
    # Виклик функції платежу
    await init_payment(message, data)
    
@router.message(Order.phone)
async def process_phone_text(message: Message, state: FSMContext):
    # Обробка контакту, якщо введено текстом
    # Додайте тут перевірку формату
    await state.update_data(phone=message.text)
    
    # Завершення FSM та ініціація платежу
    data = await state.get_data()
    await state.clear()
    
    # Виклик функції платежу
    await init_payment(message, data)
    
# --- Логіка оплати (Завдання 2) ---

async def init_payment(message: Message, order_data: dict):
    # Приклад: загальна вартість замовлення - 500 грн
    price_amount = 50000 # В копійках
    title = "Замовлення Roshen №12345"
    description = (
        f"Адреса: {order_data['address']}\n"
        f"Отримувач: {order_data['name']}\n"
        f"Телефон: {order_data['phone']}"
    )

    # Ініціація інвойсу через Telegram Payments (потрібна інтеграція з тестовим провайдером!)
    await message.bot.send_invoice(
        chat_id=message.chat.id,
        title=title,
        description=description,
        payload='roshen_order_payload_123',
        provider_token='ВСТАВТЕ_ВАШ_ТЕСТОВИЙ_ТОКЕН_PAYMENT_PROVIDER', # Наприклад, Stripe Test Token
        currency='UAH',
        prices=[LabeledPrice(label='Загальна сума', amount=price_amount)],
        start_parameter='roshen_purchase',
        provider_data=None,
        reply_markup=None # Можна додати inline клавіатуру для підтвердження
    )

# Обробник для перевірки платежу (потрібен для Telegram Payments)
@router.pre_checkout_query()
async def pre_checkout_query(pre_checkout_q: PreCheckoutQuery):
    # Завжди відповідаємо, що все гаразд
    await pre_checkout_q.bot.answer_pre_checkout_query(pre_checkout_q.id, ok=True)

# Обробник успішного платежу
@router.message(F.successful_payment)
async def successful_payment(message: Message):
    # Оновлення статусу замовлення в БД
    # await rq.update_order_status(message.successful_payment.invoice_payload, 'paid') 

    await message.answer(
        f"✅ Оплата успішна! Сума: {message.successful_payment.total_amount / 100} {message.successful_payment.currency}\n"
        f"Ваше замовлення Roshen скоро буде відправлено. Дякуємо!"
    )