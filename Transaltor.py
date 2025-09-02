import telebot
from telebot import types
from deep_translator import GoogleTranslator
from collections import defaultdict
import threading
import time

API_TOKEN = 'ino bezar'
CHANNEL_USERNAME = 'ino dos dashti chizsho bezan'
ADMIN_ID = inam bezar javab har sagi ro nade, mnm bezaria

bot = telebot.TeleBot(API_TOKEN)

user_data = defaultdict(lambda: {
    "referrals": 0,
    "ref_by": None,
    "state": None,
    "from_lang": None,
    "to_lang": None
})

def main_menu(chat_id):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add('🎯 رفرال گیری', '🌐 ترجمه')
    bot.send_message(chat_id, 'از منوی زیر انتخاب کن:', reply_markup=markup)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    if not is_user_in_channel(message.from_user.id):
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton('📢 عضویت در کانال', url='https://t.me/' + CHANNEL_USERNAME))
        markup.add(types.InlineKeyboardButton('✅ عضو شدم', callback_data='check_join'))
        bot.send_message(message.chat.id, 'لطفاً ابتدا در کانال عضو شو سپس تایید کن.', reply_markup=markup)
        return

    if message.text.startswith('/start ') and message.text != '/start':
        ref_by = message.text.split()[1]
        if ref_by != str(message.from_user.id):
            if user_data[message.from_user.id]['ref_by'] is None:
                user_data[message.from_user.id]['ref_by'] = ref_by
                user_data[int(ref_by)]['referrals'] += 1
                bot.send_message(int(ref_by), f'🎉 کاربر {message.from_user.first_name} از طریق شما عضو شد.')

    main_menu(message.chat.id)

@bot.callback_query_handler(func=lambda call: call.data == 'check_join')
def check_join_callback(call):
    if is_user_in_channel(call.from_user.id):
        main_menu(call.message.chat.id)
    else:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton('📢 عضویت در کانال', url='https://t.me/' + CHANNEL_USERNAME))
        markup.add(types.InlineKeyboardButton('✅ عضو شدم', callback_data='check_join'))
        bot.send_message(call.message.chat.id, '⛔️ هنوز عضو نشدی، دوباره امتحان کن.', reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == '🎯 رفرال گیری')
def referral_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add('🔗 لینک رفرال گیری', '👥 تعداد کسانی که آوردی', '🎁 درخواست جایزه')
    markup.add('🔙 بازگشت به منو')
    bot.send_message(message.chat.id, 'از گزینه‌های زیر انتخاب کن:', reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == '🔗 لینک رفرال گیری')
def referral_link(message):
    ref_link = f"https://t.me/{bot.get_me().username}?start={message.from_user.id}"
    bot.send_message(message.chat.id, f'🔗 لینک شما:\n{ref_link}')

@bot.message_handler(func=lambda message: message.text == '👥 تعداد کسانی که آوردی')
def referral_count(message):
    count = user_data[message.from_user.id]['referrals']
    bot.send_message(message.chat.id, f'👥 شما {count} نفر را دعوت کرده‌اید.')

@bot.message_handler(func=lambda message: message.text == '🎁 درخواست جایزه')
def request_reward(message):
    count = user_data[message.from_user.id]['referrals']
    bot.send_message(message.chat.id, '✅ درخواست شما ثبت شد. ادمین بررسی می‌کند.')
    bot.send_message(ADMIN_ID,
                     f'🎁 درخواست جایزه\n'
                     f'👤 نام: {message.from_user.first_name}\n'
                     f'🆔 آیدی عددی: {message.from_user.id}\n'
                     f'👥 تعداد دعوتی‌ها: {count}')

@bot.message_handler(func=lambda message: message.text == '🔙 بازگشت به منو')
def back_to_menu(message):
    main_menu(message.chat.id)

@bot.message_handler(func=lambda message: message.text == '🌐 ترجمه')
def translate_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)
    markup.add('🇮🇷 فارسی', '🇺🇸 انگلیسی', '🇸🇦 عربی', '🇹🇷 ترکی', '🇷🇺 روسی')
    user_data[message.from_user.id]['state'] = 'choose_from'
    bot.send_message(message.chat.id, 'از چه زبانی می‌خواهی ترجمه کنی؟', reply_markup=markup)

@bot.message_handler(func=lambda message: user_data[message.from_user.id]['state'] == 'choose_from')
def set_from_lang(message):
    langs = {'🇮🇷 فارسی': 'fa', '🇺🇸 انگلیسی': 'en', '🇸🇦 عربی': 'ar', '🇹🇷 ترکی': 'tr', '🇷🇺 روسی': 'ru'}
    lang = langs.get(message.text)
    if lang:
        user_data[message.from_user.id]['from_lang'] = lang
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=3)
        markup.add('🇮🇷 فارسی', '🇺🇸 انگلیسی', '🇸🇦 عربی', '🇹🇷 ترکی', '🇷🇺 روسی')
        user_data[message.from_user.id]['state'] = 'choose_to'
        bot.send_message(message.chat.id, 'به چه زبانی؟', reply_markup=markup)
    else:
        bot.send_message(message.chat.id, 'زبان نامعتبر است. دوباره انتخاب کن.')

@bot.message_handler(func=lambda message: user_data[message.from_user.id]['state'] == 'choose_to')
def set_to_lang(message):
    langs = {'🇮🇷 فارسی': 'fa', '🇺🇸 انگلیسی': 'en', '🇸🇦 عربی': 'ar', '🇹🇷 ترکی': 'tr', '🇷🇺 روسی': 'ru'}
    lang = langs.get(message.text)
    if lang:
        user_data[message.from_user.id]['to_lang'] = lang
        user_data[message.from_user.id]['state'] = 'await_text'
        bot.send_message(message.chat.id, '✅ لطفاً متنی که می‌خواهی ترجمه شود را بفرست:')
    else:
        bot.send_message(message.chat.id, 'زبان نامعتبر است. دوباره انتخاب کن.')

@bot.message_handler(func=lambda message: user_data[message.from_user.id]['state'] == 'await_text')
def handle_translation(message):
    from_lang = user_data[message.from_user.id]['from_lang']
    to_lang = user_data[message.from_user.id]['to_lang']
    text = message.text
    try:
        result = GoogleTranslator(source=from_lang, target=to_lang).translate(text)
        bot.send_message(message.chat.id, f'📄 ترجمه:\n{result}')
        user_data[message.from_user.id]['state'] = None
        main_menu(message.chat.id)
    except Exception:
        bot.send_message(message.chat.id, '❌ خطا در ترجمه. دوباره تلاش کن.')

def is_user_in_channel(user_id):
    try:
        member = bot.get_chat_member(f'@{CHANNEL_USERNAME}', user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

@bot.message_handler(func=lambda message: True)
def check_subscription(message):
    if not is_user_in_channel(message.from_user.id):
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton('📢 عضویت در کانال', url='https://t.me/' + CHANNEL_USERNAME))
        markup.add(types.InlineKeyboardButton('✅ عضو شدم', callback_data='check_join'))
        bot.send_message(message.chat.id, '⛔️ ابتدا باید در کانال عضو شوی:\nhttps://t.me/' + CHANNEL_USERNAME, reply_markup=markup)

def send_user_count_periodically():
    while True:
        try:
            total_users = len(user_data)
            bot.send_message(ADMIN_ID, f'📊 تعداد کاربران فعال فعلی: {total_users}')
            time.sleep(600)
        except:
            time.sleep(600)

threading.Thread(target=send_user_count_periodically, daemon=True).start()

bot.polling()