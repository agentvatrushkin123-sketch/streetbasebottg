import telebot
import os
from telebot import types
from dotenv import load_dotenv

load_dotenv()

# Добавляем токен напрямую (временное решение для тестирования)
BOT_TOKEN = os.getenv('BOT_TOKEN', '8308118957:AAEOCISDb8qxL5D2vi35d6xS0ciAq1_8tQQ')

if not BOT_TOKEN:
    print("Ошибка: BOT_TOKEN не найден!")
    print("Создайте файл .env с BOT_TOKEN=ваш_токен")
    exit(1)

bot = telebot.TeleBot(BOT_TOKEN)

# Глобальные переменные для расчета стоимости
cny = 14.3
dop_price = 0

# Создаем клавиатуры
mp = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
item1 = types.KeyboardButton('🚚Как заказать?')
item2 = types.KeyboardButton('🎯Отзывы')
item3 = types.KeyboardButton('📲Связь с менеджером')
item4 = types.KeyboardButton('🔔Группа')
item5 = types.KeyboardButton('💵Рассчитать стоимость')
item6 = types.KeyboardButton('💰Выкупы')
mp.add(item1, item2, item3, item4, item5, item6)

mp2 = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
item7 = types.KeyboardButton('👟Обувь')
item8 = types.KeyboardButton('👕Верхняя/нижняя одежда')
mp2.add(item7, item8)

mp3 = types.InlineKeyboardMarkup()
item9 = types.InlineKeyboardButton('вернуться к меню', callback_data='menu')
mp3.row(item9)


def send_photo_safe(chat_id, filename):
    """Безопасная отправка фото с проверкой"""
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(current_dir, filename)
        
        if not os.path.exists(file_path):
            print(f"Файл не найден: {file_path}")
            print(f"Текущая директория: {current_dir}")
            print(f"Содержимое директории: {os.listdir(current_dir)}")
            return False
        
        with open(file_path, 'rb') as photo:
            bot.send_photo(chat_id, photo)
        return True
        
    except Exception as e:
        print(f"Ошибка при отправке фото {filename}: {e}")
        return False


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        f'Привет, {message.from_user.first_name}!\n\n'
        'Тут ты можешь рассчитать сумму своего заказа💵\n'
        'Связаться с менеджером\n'
        '@DostavkaDewu\n'
        'Получить ответы на все свои вопросы🤔',
        reply_markup=mp
    )


@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    text = message.text.strip()
    
    if text == '💵Рассчитать стоимость':
        bot.send_message(
            message.chat.id,
            'Выберите категорию товара\n'
            'От правильного выбора категории зависит стоимость доставки',
            reply_markup=mp2
        )
        bot.register_next_step_handler(message, choose_category)
        
    elif text == '🚚Как заказать?':
        bot.send_message(
            message.chat.id,
            '1. Выберите желаемую вами позицию\n\n'
            '2. Откройте меню с размерами, а также стоимостью в юанях\n\n'
            '3. Нажмите линейку, дабы определить ваш конечный размер\n\n'
            '4. После успешного выбора размера вам остаётся лишь узнать его цену в юанях, для этого просто нажмите на него\n\n'
            'P.S. Не забудьте скопировать ссылку или артикул желаемого товара\n\n\n'
            'КАК СКОПИРОВАТЬ ССЫЛКУ?\n'
            'После перехода на страницу позиции вам необходимо нажать на кнопку сверху справа (зачастую она зелёная), во всплывающем окне выбрать пункт "скопировать"'
        )
        
        send_photo_safe(message.chat.id, '3.jpg')
        send_photo_safe(message.chat.id, '4.jpg')
        
    elif text == '📲Связь с менеджером':
        bot.send_message(message.chat.id, '📲Связь с менеджером: @DostavkaDewu')
        
    elif text == '💰Выкупы':
        bot.send_message(message.chat.id, '💰Выкупы: https://t.me/STORESTREETBASE')
        
    elif text == '🎯Отзывы':
        bot.send_message(message.chat.id, '🎯Отзывы: https://t.me/STREETBASEOTZIV')
        
    elif text == '🔔Группа':
        bot.send_message(message.chat.id, '🔔Группа: https://t.me/STORESTREETBASE')
        
    else:
        bot.send_message(message.chat.id, 'Упс! Что то пошло не так', reply_markup=mp)


def choose_category(message):
    global dop_price
    text = message.text.strip()
    
    if text == '👟Обувь':
        dop_price = 1000
    elif text == '👕Верхняя/нижняя одежда':
        dop_price = 800
    else:
        bot.send_message(message.chat.id, 'Неверный тип товара', reply_markup=mp2)
        bot.register_next_step_handler(message, choose_category)
        return
    
    send_photo_safe(message.chat.id, '1.jpg')
    send_photo_safe(message.chat.id, '2.jpg')
    
    bot.send_message(
        message.chat.id,
        'Введите цену товара в юанях ¥\n'
        '*Пожалуйста ознакомьтесь с инструкцией выше*\n\n'
        f'Курс юаня {cny}'
    )
    bot.register_next_step_handler(message, calculate_price)


def calculate_price(message):
    global cny, dop_price
    amount = message.text.strip()
    
    try:
        amount = float(amount)
        if amount <= 0:
            bot.send_message(
                message.chat.id,
                'Неправильно указана стоимость товара\n'
                'Введите ЧИСЛО больше НУЛЯ'
            )
            bot.register_next_step_handler(message, calculate_price)
            return
    except ValueError:
        bot.send_message(
            message.chat.id,
            'Неправильно указана стоимость товара\n'
            'Введите ЧИСЛО больше НУЛЯ'
        )
        bot.register_next_step_handler(message, calculate_price)
        return
    
    final_price = amount * cny + dop_price + 1500
    bot.send_message(
        message.chat.id,
        f'Итоговая цена: {final_price:.0f}₽\n\n'
        '✈️Доставка до России включена в стоимость.\n'
        '🚛 СДЭК до вашего города вы оплачиваете отдельно,\n'
        '(при получении)\n\n'
        'Оформить заказ: @DostavkaDewu',
        reply_markup=mp3
    )


@bot.callback_query_handler(func=lambda callback: True)
def callback_handler(callback):
    if callback.data == 'menu':
        bot.send_message(
            callback.message.chat.id,
            'Спасибо за использование нашего сервиса!',
            reply_markup=mp
        )
    bot.answer_callback_query(callback.id)


if __name__ == "__main__":
    print("Бот запущен...")
    print(f"Токен: {BOT_TOKEN[:10]}...")  # Выводим только начало токена для безопасности
    print(f"Текущая директория: {os.path.dirname(os.path.abspath(__file__))}")
    print(f"Файлы в директории: {os.listdir('.')}")
    
    # Проверяем наличие фото файлов
    for img in ['1.jpg', '2.jpg', '3.jpg', '4.jpg']:
        if os.path.exists(img):
            print(f"✅ Файл {img} найден")
        else:
            print(f"⚠️ Файл {img} не найден")
    
    print("Бот запускается...")
    bot.polling(none_stop=True)
