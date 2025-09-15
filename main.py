from aiogram import Bot, Dispatcher, types, F
from aiogram.filters.command import Command
import asyncio, json
from api import api_token  # Токен в отдельном файле
from aiogram import types
from functions import tod_tom_frcst, tod_frcst, yest_frcst
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from datetime import datetime

bot = Bot(token=api_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))  # классические пункты для работы с aiogram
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
            """Привет! Я бот для отправки ежедневной информации о геомагнитной активности. Если хотите, можете подписаться, нажав на кнопку, и я буду присылать вам прогноз магнитных бурь ежедневно. Со всеми командами можно ознакомиться, отправив /help""",
            reply_markup=follow_keyb)


@dp.message(Command("stats"))  # Реакция на команду stats
async def stats(message: types.Message):
    count = sum(1 for v in USERS.values() if v is True)
    await message.answer(f"Всего пользователей: {len(USERS)}\nПодписано: {count}")


@dp.message(Command('faq'))
async def faq(message: types.Message):
    await message.answer("""Вспышки на солнце вызывают геомагнитные возмущения, которые могут влиять на самочувствие людей и работу электроприборов. Люди с метеозависимостью могут обезопасить себя и заранее подготовиться, если будут знать прогноз. Для этого и был создан этот бот.\n
<a href='https://xras.ru/'>Бот берёт информацию с сайта лаборатории солнечной астрономии и гелиофизического приборостроения ИКИ РАН и ИСЗФ СО РАН.</a> Информация представлена для часового пояса UTC+3 и средних широт. Сила бури измеряется в K-индексе, он варьируется от 0 до 9 для трехчасовых интервалов. Интенсивность шторма представлена с использованием G-индекса. По этой шкале магнитные бури подразделяются на уровни от G1 (слабые бури) до G5 (экстремально сильные бури). Бот сам сообщит вам уровень бури в уведомлении. 

Обратите внимание, что информация является лишь прогнозом, может меняться или не подтвердиться.""", disable_web_page_preview=True)


@dp.message(Command("help"))  # Реакция на команду help
async def ahelp(message: types.Message):
    await message.answer("""/start - о боте, подписаться или отписаться
/get_forecast - увидеть прогноз
/today - прогноз на сегодня по часам
/yesterday - информация о прошедших днях
/faq - справочная информация""")


@dp.message(Command("today"))  # Реакция на команду today
async def today(message: types.Message):
    result = tod_frcst()
    await message.answer(result)

@dp.message(Command("yesterday"))
async def yest(message: types.Message):
    result = yest_frcst()
    await message.answer(result)

@dp.message(Command("get_forecast"))  # Реакция на команду today
async def today(message: types.Message):
    result = tod_tom_frcst()
    await message.answer(result)

@dp.message(Command("send_morning"))
async def morning(message: types.Message):
    if message.from_user.id == 397472187:
        result = tod_tom_frcst()
        for el in USERS:
            if USERS[el] is True:
                try:
                    await bot.send_message(el, result)
                except:
                    USERS[el] = False
                    # по моему опыту ошибка происходит только если чел заблокировал бота так что можно его сразу отписать чтобы время не тратить
        await message.answer('Готово')
        with open('users.json', 'w') as fp:
            json.dump(USERS, fp)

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


async def main():
    #scheduler = AsyncIOScheduler()
    #scheduler.add_job(morning, 'cron', hour=9, minute=40, start_date=datetime.now())
    #scheduler.start()
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
