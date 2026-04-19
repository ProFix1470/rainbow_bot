import telebot
from telebot.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
import random
from flask import Flask
import threading
import os

app = Flask(__name__)

@app.route('/')
def home():
    return "Бот работает!"

@app.route('/health')
def health():
    return "OK"

TOKEN = "8092334988:AAGzXAh1CGdKc83Z3K994-eDSPBK5DpeiSU"
bot = telebot.TeleBot(TOKEN)

# ==================== 100 ЧИСТЫХ ЦВЕТОВ ====================

COLORS = [
    # Красные
    "Алый", "Багровый", "Бардовый", "Карминный", "Киноварный",
    "Красный", "Малиновый", "Пунцовый", "Рубиновый", "Румяный",

    # Розовые
    "Розовый", "Фуксия", "Маджента", "Карминно-розовый", "Ярко-розовый",
    "Нежно-розовый", "Пыльно-розовый", "Лососевый", "Коралловый", "Пастельно-розовый",

    # Оранжевые
    "Оранжевый", "Медный", "Янтарный", "Огненный", "Терракотовый",
    "Персиковый", "Абрикосовый", "Мандариновый", "Тыквенный", "Рыжий",

    # Жёлтые
    "Жёлтый", "Золотистый", "Лимонный", "Горчичный", "Шафрановый",
    "Канареечный", "Соломенный", "Песочный", "Палевый", "Медовый",

    # Зелёные
    "Зелёный", "Изумрудный", "Мятный", "Оливковый", "Фисташковый",
    "Хаки", "Лаймовый", "Малахитовый", "Нефритовый", "Травяной",

    # Голубые
    "Голубой", "Бирюзовый", "Лазурный", "Аквамариновый", "Небесный",
    "Пастельно-голубой", "Морской", "Сапфировый", "Циан", "Электрик",

    # Синие
    "Синий", "Ультрамарин", "Индиго", "Кобальтовый", "Тёмно-синий",
    "Чёрно-синий", "Серо-синий", "Стальной", "Глубокий синий", "Ночной",

    # Фиолетовые
    "Фиолетовый", "Лиловый", "Сирень", "Лавандовый", "Аметистовый",
    "Пурпурный", "Баклажановый", "Сливовый", "Чернильный", "Глициниевый",

    # Коричневые
    "Коричневый", "Каштановый", "Ореховый", "Кофейный", "Шоколадный",
    "Бежевый", "Кремовый", "Пепельный", "Древесный", "Мохнатый",

    # Серые и чёрные
    "Чёрный", "Угольный", "Тёмно-серый", "Серый", "Светло-серый",
    "Дымчатый", "Перламутровый", "Жемчужный", "Стальной", "Аспидный",

    # Белые и светлые
    "Белый", "Молочный", "Сливки", "Айвори", "Пудровый",
    "Песочный", "Ванильный", "Мраморный", "Ледяной", "Снежный"
]


# ==================== КНОПКИ ====================

def main_menu():
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    keyboard.add(
        KeyboardButton("🎮 Начать игру"),
        KeyboardButton("👋 Присоединиться"),
        KeyboardButton("🌈 Следующий раунд"),
        KeyboardButton("📸 Остановить сбор"),
        KeyboardButton("📊 Статус"),
        KeyboardButton("❌ Завершить игру")
    )
    return keyboard


def vote_buttons(photo_count):
    keyboard = InlineKeyboardMarkup(row_width=3)
    buttons = []
    for i in range(1, photo_count + 1):
        buttons.append(InlineKeyboardButton(f"📷 Фото {i}", callback_data=f"vote_{i}"))
    keyboard.add(*buttons)
    return keyboard


# ==================== ОСТАЛЬНАЯ ЛОГИКА ====================

players = []
submissions = {}
game_active = False
current_color = ""
waiting_for_photos = False
current_round = 0
admin_id = None


def get_random_color():
    return random.choice(COLORS)


@bot.message_handler(commands=['start'])
def start_cmd(message: Message):
    bot.send_message(message.chat.id,
                     "🎮 *ИГРА 'РАДУГА'* 🎮\n\n"
                     "🎨 100 разных цветов!\n"
                     "🌈 Каждый раунд - новый случайный цвет!\n\n"
                     "👇 Используй кнопки внизу экрана 👇",
                     parse_mode="Markdown",
                     reply_markup=main_menu())


@bot.message_handler(func=lambda message: message.text == "🎮 Начать игру")
def start_game(message: Message):
    global game_active, players, submissions, current_round, admin_id
    if game_active:
        bot.reply_to(message, "⚠️ Игра уже идёт!")
        return
    game_active = True
    players = []
    submissions = {}
    current_round = 0
    admin_id = message.from_user.id
    bot.reply_to(message,
                 f"🎮 Игра запущена админом {message.from_user.first_name}!\n\n"
                 f"👥 Напишите '👋 Присоединиться' или нажмите кнопку",
                 reply_markup=main_menu())


@bot.message_handler(func=lambda message: message.text == "👋 Присоединиться")
def join_game(message: Message):
    global players
    if not game_active:
        bot.reply_to(message, "❌ Игра не запущена! Нажмите '🎮 Начать игру'")
        return
    if message.from_user.id in players:
        bot.reply_to(message, f"✅ Вы уже в игре! Игроков: {len(players)}")
        return
    players.append(message.from_user.id)
    bot.reply_to(message,
                 f"✅ {message.from_user.first_name} присоединился!\n"
                 f"👥 Теперь игроков: {len(players)}")


@bot.message_handler(func=lambda message: message.text == "🌈 Следующий раунд")
def next_round(message: Message):
    global current_color, waiting_for_photos, submissions, current_round

    if not game_active:
        bot.reply_to(message, "❌ Игра не запущена!")
        return
    if len(players) < 2:
        bot.reply_to(message, f"❌ Нужно минимум 2 игрока! Сейчас: {len(players)}")
        return

    current_round += 1
    current_color = get_random_color()
    waiting_for_photos = True
    submissions = {}

    bot.send_message(message.chat.id,
                     f"🌈 *РАУНД {current_round}*\n"
                     f"🎨 *Цвет: {current_color}*\n\n"
                     f"📸 Каждый игрок должен отправить мне в ЛИЧКУ фото на этот цвет!\n\n"
                     f"📊 Статус: 0/{len(players)}\n\n"
                     f"⏰ Когда все отправят - админ нажимает '📸 Остановить сбор'",
                     parse_mode="Markdown")

    # Оповещаем в личку
    for p in players:
        try:
            bot.send_message(p,
                             f"🎨 Новый раунд!\nЦвет: {current_color}\nОтправь фото мне в этот чат")
        except:
            pass


@bot.message_handler(func=lambda message: message.text == "📸 Остановить сбор")
def stop_photos(message: Message):
    global waiting_for_photos

    if not waiting_for_photos:
        bot.reply_to(message, "❌ Сбор фото не идёт!")
        return
    if len(submissions) == 0:
        bot.reply_to(message, "❌ Никто не отправил фото! Раунд отменяется.")
        waiting_for_photos = False
        return

    waiting_for_photos = False
    bot.reply_to(message, f"📸 Сбор остановлен! Получено {len(submissions)}/{len(players)} фото")
    publish_photos(message.chat.id)


@bot.message_handler(content_types=['photo'])
def handle_photo(message: Message):
    if not waiting_for_photos:
        bot.reply_to(message, "❌ Сейчас не идёт сбор фото")
        return
    if message.from_user.id not in players:
        bot.reply_to(message, "❌ Вы не участвуете в игре")
        return
    if message.from_user.id in submissions:
        bot.reply_to(message, f"⚠️ Вы уже отправили фото на цвет {current_color}")
        return

    file_id = message.photo[-1].file_id
    submissions[message.from_user.id] = file_id
    bot.reply_to(message,
                 f"✅ Фото на цвет {current_color} получено!\n"
                 f"📊 Отправлено: {len(submissions)}/{len(players)}")


def publish_photos(chat_id):
    photo_list = list(submissions.items())
    bot.send_message(chat_id, "📸 *ГОЛОСОВАНИЕ*\nВыберите фото, которое выбывает:", parse_mode="Markdown")

    for i, (user_id, file_id) in enumerate(photo_list, 1):
        bot.send_photo(chat_id, file_id, caption=f"📷 Фото {i}")

    bot.send_message(chat_id, "👇 Нажми на кнопку с номером фото, которое выбывает 👇",
                     reply_markup=vote_buttons(len(photo_list)))


@bot.callback_query_handler(func=lambda call: call.data.startswith("vote_"))
def handle_vote(call):
    photo_num = int(call.data.split("_")[1])
    photo_list = list(submissions.items())

    if photo_num < 1 or photo_num > len(photo_list):
        bot.answer_callback_query(call.id, "Неверный номер!")
        return

    loser_id = photo_list[photo_num - 1][0]
    loser_name = "Игрок"
    try:
        loser_name = bot.get_chat(loser_id).first_name
    except:
        pass

    global players
    players.remove(loser_id)

    bot.edit_message_text(f"💀 ВЫБЫВАЕТ: {loser_name} 💀\nОсталось игроков: {len(players)}",
                          call.message.chat.id, call.message.message_id)

    if len(players) == 1:
        winner_id = players[0]
        winner_name = "Игрок"
        try:
            winner_name = bot.get_chat(winner_id).first_name
        except:
            pass
        bot.send_message(call.message.chat.id, f"🏆 ПОБЕДИТЕЛЬ: {winner_name}! 🏆\nИгра завершена!")
        global game_active
        game_active = False
    else:
        bot.send_message(call.message.chat.id, "🌈 Нажмите 'Следующий раунд' чтобы продолжить!")


@bot.message_handler(func=lambda message: message.text == "📊 Статус")
def status_cmd(message: Message):
    status = f"📊 *СТАТУС*\n\n"
    status += f"Игра активна: {'✅ Да' if game_active else '❌ Нет'}\n"
    status += f"Игроков: {len(players)}\n"
    status += f"Раунд: {current_round}\n"
    status += f"Цвет: {current_color if current_color else '—'}\n"
    status += f"Сбор фото: {'🔄 Идёт' if waiting_for_photos else '⏹️ Завершён'}\n"
    status += f"Отправили: {len(submissions)}/{len(players)}"
    bot.reply_to(message, status, parse_mode="Markdown")


@bot.message_handler(func=lambda message: message.text == "❌ Завершить игру")
def end_game(message: Message):
    global game_active, players, submissions
    game_active = False
    players = []
    submissions = {}
    bot.reply_to(message, "❌ Игра завершена!")


print("🎮 БОТ ЗАПУЩЕН! 100 цветов в игре!")
if __name__ == "__main__":
    # Запускаем бота в отдельном потоке
    bot_thread = threading.Thread(target=bot.infinity_polling)
    bot_thread.start()

    # Запускаем Flask для Render
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
