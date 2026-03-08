import telebot
import pandas as pd
from telebot import types
import os

token = '8500312032:AAGqmFHYQ1UJBQQCfXtPKmIE8eQfk2huEZA'

bot = telebot.TeleBot(token)

status = ''

new_product = {}
def get_next_id():
    file_path = 'products.csv'
    # Проверяем физическое наличие файла и его размер
    if os.path.isfile(file_path) and os.path.getsize(file_path) > 0:
        df = pd.read_csv(file_path)
        # Проверяем, есть ли в таблице хотя бы одна строка данных
        if not df.empty and 'id' in df.columns:
            # Превращаем в числа, чтобы избежать ошибок с текстом
            max_val = pd.to_numeric(df['id'], errors='coerce').max()
            # Если после конвертации получили число — прибавляем 1
            if pd.notna(max_val):
                return int(max_val + 1)
    
    # Если файл пустой, не существует или в нем нет id — начинаем с 1
    return 1
# В начале кода
new_product['id'] = get_next_id()

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup(row_width=1)
    item1 = types.InlineKeyboardButton("Я админ", callback_data='admin')
    item2 = types.InlineKeyboardButton("Я пользователь", callback_data='user')
    markup.add(item1, item2)
    bot.send_message(message.chat.id, 'Выберите опцию бота', reply_markup=markup)


@bot.callback_query_handler(func=lambda call: True)
def callback_worker(call):
    global status
    if call.data == 'admin':
        bot.send_message(call.message.chat.id, 'Введите пароль')
        status = 'admin'
    elif call.data == 'user':
        markup = types.InlineKeyboardMarkup(row_width=1)
        item1 = types.InlineKeyboardButton("Посмотреть варианты", callback_data='variants')
        item2 = types.InlineKeyboardButton("Связаться с админом", url='https://t.me/LaCooke')
        markup.add(item1, item2)
        bot.send_message(call.message.chat.id, 'Привет! Я бот BicerOK! Тут можно купить бисерные изделия.', reply_markup=markup)
        
        
    elif call.data == 'new_product':
        status = 'product_name'
        bot.send_message(call.message.chat.id, 'Отправьте имя товара')
        
    elif call.data == 'variants':
        df = pd.read_csv('products.csv')
        datas = df.values
        if not df.empty():
            bot.send_message(call.message.chat.id, '❗Пока нет доступных товаров')
            print('AA')
        
        for i in datas:
            print(datas)
            with open(i[4], 'rb') as photo:
                markup = types.InlineKeyboardMarkup(row_width=1)
                item = types.InlineKeyboardButton("Связаться с админом по поводу товара", url='https://t.me/LaCooke')
                markup.add(item)
                bot.send_photo(call.message.chat.id, photo, f"{i[1]} \n{i[2]} \nЦена: {i[3]}", reply_markup=markup)
            print(i[0], i[1], i[2], i[3])
        
    elif call.data == 'delete_product':
        df = pd.read_csv('products.csv')
        datas = df.values
        
        for i in datas:
            print(datas)
            with open(i[4], 'rb') as photo:
                markup = types.InlineKeyboardMarkup(row_width=1)
                item = types.InlineKeyboardButton("Удалить", callback_data=f'remove{i[0]}')
                markup.add(item)
                bot.send_photo(call.message.chat.id, photo, f"{i[1]} \n{i[2]} \nЦена: {i[3]}", reply_markup=markup)
                
    elif 'remove' in call.data:
        id = int(call.data.replace("remove", ""))
        df = pd.read_csv('products.csv')
        df = df[df['id'] != int(id)]
        df.to_csv('products.csv', index=False, encoding='utf-8')
        bot.send_message(call.message.chat.id, 'Товар удален!')
    
@bot.message_handler(func=lambda message: True)
def handle_all_text(message):
    global status
    global new_product
    if status == 'admin':
        if message.text == 'admin':
            markup = types.InlineKeyboardMarkup(row_width=1)
            item1 = types.InlineKeyboardButton('Удалить товар', callback_data='delete_product')
            item2 = types.InlineKeyboardButton("Добавить товар", callback_data='new_product')
            markup.add(item1, item2)
            bot.send_message(message.chat.id, 'Успешный вход!', reply_markup=markup)
            status = ''
        else:
            bot.send_message(message.chat.id, 'Неверный пароль! Попробуйте еще раз')
            
    elif status == 'product_name':
        new_product['name'] = message.text
        status = 'product_desc'
        bot.send_message(message.chat.id, 'Отправьте описаие товара')
    elif status == 'product_desc':
        new_product['desc'] = message.text
        status = 'product_price'
        bot.send_message(message.chat.id, 'Отправьте цену товара')
    elif status == 'product_price':
        new_product['price'] = message.text
        status = 'product_photo'
        bot.send_message(message.chat.id, 'Отправьте фото товара')
        
        
@bot.message_handler(content_types=['photo'])
def save_photo(message):
    global new_product
    global status
    if status == 'product_photo':
        # 1. Получаем ID самого качественного фото (последнее в списке)
        file_info = bot.get_file(message.photo[-1].file_id)
        
        # 2. Скачиваем файл через метод download_file
        downloaded_file = bot.download_file(file_info.file_path)
        
        # 3. Формируем путь и имя файла (используем file_id, чтобы имена не повторялись)
        save_path = f'/home/superrp/projects/BicerOK/BicerOKProjecttypoy/frontend/src/assets/{message.photo[-1].file_id}.jpg'
        
        # 4. Сохраняем файл на диск
        with open(save_path, 'wb') as new_file:
            new_file.write(downloaded_file)
        new_product['photo'] = save_path
        status = ''
        
        df_new = pd.DataFrame([new_product])
        
        
        # Проверяем, существует ли файл. Если нет — пишем с заголовками, 
        # если есть — дописываем без заголовков (header=False)
        import os
        file_exists = os.path.isfile('products.csv')
        
        df_new.to_csv('products.csv', mode='a', index=False, header=not file_exists, encoding='utf-8')
        
        bot.send_message(message.chat.id, 'Товар опубликован! Итог:')
        with open(save_path, 'rb') as photo:
            markup = types.InlineKeyboardMarkup(row_width=1)
            #item1 = types.InlineKeyboardButton("Посмотреть действия пользователей", callback_data='usersdo')
            item2 = types.InlineKeyboardButton("Добавить товар", callback_data='new_product')
            markup.add(item2)
            bot.send_photo(message.chat.id, photo, f"{new_product['name']} \n{new_product['desc']} \nЦена: {new_product['price']}", reply_markup=markup)
            
        new_product = {}
        new_product['id'] = get_next_id()        

bot.polling(non_stop=True)