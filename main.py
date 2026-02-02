import telebot
import time
import random
import threading
import json
import os
import requests 
from telebot import types

# --- ⚙️ إعدادات المطور ---
API_TOKEN = '8325189195:AAFGXt0yw0Z94vqli5p8oo2c5rTfNZz3bC0'
MY_ID = 8496736697              # ضع ID حسابك هنا
MY_USER = "Dr_sadam_x" 
MY_CHANNEL = "https://t.me/A_T_HK" 
# -------------------------

bot = telebot.TeleBot(API_TOKEN)
DATA_FILE = "bot_data.json"

# --- 📂 إدارة البيانات ---
def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except: return {}
    return {}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

chat_configs = load_data()
active_threads = set()

# --- 📖 جلب القرآن ---
def get_random_ayah():
    try:
        response = requests.get("https://api.alquran.cloud/v1/ayah/random")
        if response.status_code == 200:
            data = response.json()
            return f"﴿ {data['data']['text']} ﴾\n\n سورة {data['data']['surah']['name']} | آية {data['data']['numberInSurah']} 🤍"
    except: return "﴿ أَلَا بِذِكْرِ اللَّهِ تَطْمَئِنُّ الْقُلُوبُ ﴾"

# --- 🚀 محرك الإرسال ---
def individual_sender(chat_id):
    chat_id_str = str(chat_id)
    if chat_id_str in active_threads: return
    active_threads.add(chat_id_str)
    while chat_id_str in chat_configs:
        try:
            interval = float(chat_configs[chat_id_str])
            bot.send_message(chat_id, f"*{get_random_ayah()}*", parse_mode='Markdown')
            time.sleep(interval)
        except: break
    active_threads.discard(chat_id_str)

# --- 🛠️ لوحة تحكم المطور والبداية ---
@bot.message_handler(commands=['start', 'admin'])
def start_admin(message):
    if message.chat.type == 'private':
        chat_id_str = str(message.chat.id)
        if chat_id_str not in chat_configs:
            chat_configs[chat_id_str] = 3600
            save_data(chat_configs)
            threading.Thread(target=individual_sender, args=(message.chat.id,), daemon=True).start()

        if message.from_user.id == MY_ID:
            markup = types.InlineKeyboardMarkup()
            markup.add(types.InlineKeyboardButton("إرسال إذاعة 📢", callback_data="broadcast_msg"))
            markup.add(types.InlineKeyboardButton("الإحصائيات 📊", callback_data="view_stats"))
            bot.reply_to(message, f"👋 أهلاً بك يا مطور\n\nالمشتركين حالياً: {len(chat_configs)}", reply_markup=markup)
        else:
            bot.reply_to(message, "أهلاً بك في بوت القرآن الكريم 🌸\nالبوت يعمل تلقائياً كل ساعة.")

# --- 🛰️ معالجة أزرار المطور ---
@bot.callback_query_handler(func=lambda call: call.data in ["broadcast_msg", "view_stats"])
def admin_callbacks(call):
    if call.from_user.id != MY_ID: return
    if call.data == "view_stats":
        bot.answer_callback_query(call.id)
        bot.edit_message_text(f"📊 **إحصائيات البوت:**\nعدد المحادثات: `{len(chat_configs)}`", call.message.chat.id, call.message.message_id, parse_mode='Markdown')
    elif call.data == "broadcast_msg":
        msg = bot.send_message(call.message.chat.id, "📧 أرسل الآن الرسالة التي تريد إذاعتها:")
        bot.register_next_step_handler(msg, perform_broadcast)

def perform_broadcast(message):
    if message.from_user.id != MY_ID: return
    text = message.text
    success, fail = 0, 0
    status_msg = bot.send_message(MY_ID, "⏳ جاري الإرسال...")
    for c_id in list(chat_configs.keys()):
        try:
            bot.send_message(c_id, text)
            success += 1
        except: fail += 1
    bot.edit_message_text(f"✅ تم الإرسال لـ {success}\n❌ فشل لـ {fail}", MY_ID, status_msg.message_id)

# --- ⚡ قائمة التفعيل وخيارات الوقت (من ثانية لأسبوع) ---
@bot.message_handler(func=lambda m: m.text == "تفعيل")
def menu(message):
    markup = types.InlineKeyboardMarkup(row_width=3)
    btns = [
        types.InlineKeyboardButton("ثانية ⚡", callback_data="speed_1"),
        types.InlineKeyboardButton("5 ثوانٍ", callback_data="speed_5"),
        types.InlineKeyboardButton("30 ثانية", callback_data="speed_30"),
        types.InlineKeyboardButton("دقيقة", callback_data="speed_60"),
        types.InlineKeyboardButton("5 دقائق", callback_data="speed_300"),
        types.InlineKeyboardButton("ساعة ⏱️", callback_data="speed_3600"),
        types.InlineKeyboardButton("6 ساعات", callback_data="speed_21600"),
        types.InlineKeyboardButton("يوم كامل 📅", callback_data="speed_86400"),
        types.InlineKeyboardButton("أسبوع 🗓️", callback_data="speed_604800")
    ]
    markup.add(*btns)
    bot.reply_to(message, "⚙️ **إعدادات سرعة الإرسال:**\nاختر الوقت المناسب من القائمة أدناه:", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("speed_"))
def set_speed(call):
    speed_seconds = call.data.split("_")[1]
    chat_id_str = str(call.message.chat.id)
    chat_configs[chat_id_str] = speed_seconds
    save_data(chat_configs)
    
    # تحويل الثواني لنص مفهوم للتأكيد
    labels = {"1":"ثانية واحدة", "5":"5 ثوانٍ", "30":"30 ثانية", "60":"دقيقة", 
              "300":"5 دقائق", "3600":"ساعة", "21600":"6 ساعات", "86400":"يوم", "604800":"أسبوع"}
    
    readable_time = labels.get(speed_seconds, speed_seconds + " ثانية")
    bot.edit_message_text(f"✅ تم ضبط سرعة الإرسال على: **{readable_time}**.", call.message.chat.id, call.message.message_id, parse_mode='Markdown')
    threading.Thread(target=individual_sender, args=(int(call.message.chat.id),), daemon=True).start()

# --- 🏁 التشغيل ---
if __name__ == "__main__":
    for c_id in list(chat_configs.keys()):
        threading.Thread(target=individual_sender, args=(int(c_id),), daemon=True).start()
    bot.infinity_polling()
