import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.storage.memory import MemoryStorage


# Создаем бота и диспетчер
bot = Bot(token="YOUR_TOKEN_HERE")
dp = Dispatcher(storage=MemoryStorage())


# Определяем состояния
class UserForm(StatesGroup):
    gender = State()
    name = State()
    age = State()
    newsletter = State()


# Клавиатура для выбора пола
gender_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Мужской"), KeyboardButton(text="Женский")]
    ],
    resize_keyboard=True
)


# Инлайн-клавиатура для подписки на новости
newsletter_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="Да", callback_data="newsletter_yes")]
    ]
)


# Обработчик команды /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await state.set_state(UserForm.gender)
    await message.answer("Выберите ваш пол:", reply_markup=gender_keyboard)


# Обработчик выбора пола
@dp.message(UserForm.gender, F.text.in_(["Мужской", "Женский"]))
async def process_gender(message: types.Message, state: FSMContext):
    await state.update_data(gender=message.text)
    await state.set_state(UserForm.name)
    await message.answer("Введите ваше имя:", reply_markup=types.ReplyKeyboardRemove())


# Обработчик имени
@dp.message(UserForm.name)
async def process_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(UserForm.age)
    await message.answer("Введите ваш возраст:")


# Обработчик корректного возраста (с лямбда-фильтром)
@dp.message(
    UserForm.age,
    F.text.func(lambda text: text.isdigit() and 18 <= int(text) <= 100)
)
async def process_age(message: types.Message, state: FSMContext):
    age = int(message.text)
    await state.update_data(age=age)
    await state.set_state(UserForm.newsletter)
    
    # Получаем все данные
    data = await state.get_data()
    
    await message.answer(
        f"Спасибо! Ваши данные:\n"
        f"Пол: {data['gender']}\n"
        f"Имя: {data['name']}\n"
        f"Возраст: {data['age']}\n\n"
        f"Хотите получать новости от нас?",
        reply_markup=newsletter_keyboard
    )


# Обработчик некорректного возраста
@dp.message(UserForm.age)
async def process_age_invalid(message: types.Message, state: FSMContext):
    await message.answer("Пожалуйста, введите корректный возраст (число от 18 до 100):")


# Обработчик инлайн-кнопки подписки
@dp.callback_query(UserForm.newsletter, F.data == "newsletter_yes")
async def process_newsletter(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text("Спасибо!")
    await state.clear()


# Запуск бота
async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
