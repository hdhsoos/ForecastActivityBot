from aiogram import Bot, Dispatcher, types, F
from aiogram.filters.command import Command
import asyncio, json, aioschedule
from api import api_token  # Токен в отдельном файле
from aiogram import types
from functions import get_info

bot = Bot(token=api_token)  # классические пункты для работы с aiogram
dp = Dispatcher()
with open('users.json', 'r') as fh:
    USERS = json.load(fh)
    # id: is_followed

buttons = [[types.InlineKeyboardButton(text="Подписаться", callback_data="follow")]]
follow_keyb = types.InlineKeyboardMarkup(inline_keyboard=buttons)

buttons = [[types.InlineKeyboardButton(text="Отписаться", callback_data="unfollow")]]
unfollow_keyb = types.InlineKeyboardMarkup(inline_keyboard=buttons)


@dp.message(Command("start"))  # Реакция на команду старт
async def send_welcome(message: types.Message):
    global USERS
    if str(message.from_user.id) not in USERS:  # если пользователь заходит впервые
        # save_log('Новый пользователь: {} '.format(str(message.from_user.id)))
        USERS[str(message.from_user.id)] = False
        with open('users.json', 'w') as fp:
            json.dump(USERS, fp)  # сохранили :)
    if USERS[str(message.from_user.id)] is True:
        await message.answer(
            """Привет! Я бот для отправки ежедневной информации о геомагнитной активности. Если хотите, можете отписаться от рассылки, нажав на кнопку.""",
            reply_markup=unfollow_keyb)
    elif USERS[str(message.from_user.id)] is False:
        await message.answer(
            """Привет! Я бот для отправки ежедневной информации о геомагнитной активности. Если хотите, можете подписаться, нажав на кнопку.""",
            reply_markup=follow_keyb)


@dp.message(Command("stats"))  # Реакция на команду stats
async def stats(message: types.Message):
    count = sum(1 for v in USERS.values() if v == 0)
    await message.answer(f"Всего пользователей: {len(USERS)}\nПодписано: {count}")


"""
@dp.message_handler(commands=['faq'])
async def faq(message: types.Message):
    await message.answer("""""")"""


@dp.message(Command("help"))  # Реакция на команду help
async def ahelp(message: types.Message):
    await message.answer("""/start - о боте, подписаться или отписаться
/today - информация о текущей ситуации""")


@dp.message(Command("today"))  # Реакция на команду today
async def today(message: types.Message):
    await message.answer("""Потом тут что-то будет""")

async def morning():
    result = get_info()
    for el in USERS:
        if USERS[el] is True:
            try:
                await bot.send_message(el, result)
            except:
                pass  # ну не отправилось и не отправилось че бубнить то


@dp.callback_query()
async def callbacks_num(callback: types.CallbackQuery):
    global FLAG
    action = callback.data
    if action == 'follow':
        USERS[str(callback.from_user.id)] = True
        with open('users.json', 'w') as fp:
            json.dump(USERS, fp)
        await callback.message.edit_text(
            "Вы подписались. Чтобы отписаться, снова отправьте команду /start или нажмите на кнопку.",
            reply_markup=unfollow_keyb)

    elif action == 'unfollow':
        USERS[str(callback.from_user.id)] = False
        with open('users.json', 'w') as fp:
            json.dump(USERS, fp)
        await callback.message.edit_text(
            "Вы отписались. Если вдруг понадоблюсь, подписывайтесь снова, отправив команду /start или нажав на кнопку.",
            reply_markup=follow_keyb)


@dp.message(F.text)  # Обработка любых текстовых сообщений
async def new_text(message: types.Message):
    await message.answer(
        "Я не создан для общения, только для уведомлений 🔆 Можете подписаться или отписаться, отправив команду /start")


async def scheduler():
    # эта функция проверяет, есть ли 7:00 и если есть, делает напоминание
    aioschedule.every().day.at("16:46").do(asyncio.create_task(morning()))
    # aioschedule.every().day.at("18:00").do(tomorrow)
    while True:
        await aioschedule.run_pending()
        await asyncio.sleep(1)


async def main():
    asyncio.create_task(scheduler())
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
