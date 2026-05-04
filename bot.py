import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
import sqlite3
import threading
import time
import subprocess
import os
import re
import requests
import json
from datetime import datetime

# ==================== KONFIGURATSIYA ====================
BOT_TOKEN = "8734482130:AAGg_kg2l2qct3wvgMYm-YaR86vCFcSdt4M"
ADMIN_ID = 8426582765
CHANNEL_USERNAME = "@vsf_lvl"
DEVELOPER_USERNAME = "@vsf911"

# Bot narxlari
PRICES = {
    "video_downloader": 30000,
    "ai_image": 40000,
    "ai_video": 80000,
    "sms_bomber": 20000
}

# Bot kodlari fayllari (siz yuklagan fayllar)
BOT_CODES = {
    "video_downloader": "Download_bot.py",
    "ai_image": "NanoBanana2.php",
    "ai_video": "veo3.py",
    "sms_bomber": "smsv2,1.php"
}

# ==================== DATABASE ====================
conn = sqlite3.connect('vsf_bot.db', check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    first_name TEXT,
    balance INTEGER DEFAULT 5000,
    referrer_id INTEGER DEFAULT 0,
    is_premium INTEGER DEFAULT 0,
    premium_balance INTEGER DEFAULT 0,
    created_at TEXT
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS user_bots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    bot_type TEXT,
    bot_token TEXT,
    chat_id TEXT,
    bot_name TEXT,
    status TEXT DEFAULT 'stopped',
    users_count INTEGER DEFAULT 0,
    created_at TEXT
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS premium_users (
    user_id INTEGER PRIMARY KEY,
    balance INTEGER DEFAULT 0,
    added_by INTEGER,
    added_at TEXT
)
''')

conn.commit()

# ==================== YORDAMCHI FUNKSIYALAR ====================
def add_user(user_id, username, first_name, referrer_id=None):
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    if not cursor.fetchone():
        balance = 5000
        ref_bonus = 0
        
        if referrer_id and referrer_id != user_id:
            cursor.execute("SELECT * FROM users WHERE user_id = ?", (referrer_id,))
            if cursor.fetchone():
                balance = 0
                cursor.execute("UPDATE users SET balance = balance + 5000 WHERE user_id = ?", (referrer_id,))
                conn.commit()
                ref_bonus = 5000
                try:
                    telebot.TeleBot(BOT_TOKEN).send_message(referrer_id, f"🎉 Sizning referralingiz {first_name} botni ishga tushirdi!\n💰 Hisobingizga +5000 so‘m qo‘shildi!")
                except:
                    pass
        
        cursor.execute('''
            INSERT INTO users (user_id, username, first_name, balance, referrer_id, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, username, first_name, balance, referrer_id if referrer_id else 0, datetime.now().isoformat()))
        conn.commit()
        return ref_bonus
    return 0

def get_user_balance(user_id):
    cursor.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    if row:
        return row[0]
    
    cursor.execute("SELECT balance FROM premium_users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    if row:
        return row[0]
    return 0

def get_user_bots(user_id):
    cursor.execute("SELECT * FROM user_bots WHERE user_id = ?", (user_id,))
    return cursor.fetchall()

def add_user_bot(user_id, bot_type, bot_token, chat_id, bot_name):
    cursor.execute('''
        INSERT INTO user_bots (user_id, bot_type, bot_token, chat_id, bot_name, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user_id, bot_type, bot_token, chat_id, bot_name, datetime.now().isoformat()))
    conn.commit()
    return cursor.lastrowid

def update_bot_status(bot_id, status):
    cursor.execute("UPDATE user_bots SET status = ? WHERE id = ?", (status, bot_id))
    conn.commit()

def delete_user_bot(bot_id, user_id):
    cursor.execute("DELETE FROM user_bots WHERE id = ? AND user_id = ?", (bot_id, user_id))
    conn.commit()

def is_premium(user_id):
    cursor.execute("SELECT * FROM premium_users WHERE user_id = ?", (user_id,))
    return cursor.fetchone() is not None

def get_premium_balance(user_id):
    cursor.execute("SELECT balance FROM premium_users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    return row[0] if row else 0

def deduct_balance(user_id, amount):
    if is_premium(user_id):
        cursor.execute("UPDATE premium_users SET balance = balance - ? WHERE user_id = ?", (amount, user_id))
    else:
        cursor.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (amount, user_id))
    conn.commit()

# ==================== BOT KODLARINI HOSTING QILISH ====================
def host_bot(bot_type, bot_token, chat_id, user_id):
    """Botni hosting qilish"""
    bot_code_path = BOT_CODES.get(bot_type)
    if not bot_code_path or not os.path.exists(bot_code_path):
        return False, "Bot kodi topilmadi!"
    
    with open(bot_code_path, 'r', encoding='utf-8') as f:
        code = f.read()
    
    # Token va chat ID ni almashtirish
    code = code.replace("BOT_TOKEN", bot_token)
    if bot_type == "video_downloader":
        code = code.replace("BOT_TOKEN", bot_token)
    elif bot_type == "ai_video":
        code = code.replace("VETREX_TOKEN", bot_token)
    elif bot_type == "ai_image":
        code = code.replace("$z1='zzzzzzz'", f"$z1='{bot_token}'")
    elif bot_type == "sms_bomber":
        code = code.replace("BOT_TOKEN", bot_token)
    
    # Bot faylini saqlash
    bot_filename = f"hosted_bots/bot_{user_id}_{bot_type}_{int(time.time())}.py"
    os.makedirs("hosted_bots", exist_ok=True)
    
    with open(bot_filename, 'w', encoding='utf-8') as f:
        f.write(code)
    
    # Botni ishga tushirish
    try:
        process = subprocess.Popen(
            ["python3", bot_filename],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True
        )
        return True, bot_filename
    except Exception as e:
        return False, str(e)

# ==================== TELEGRAM BOT ====================
bot = telebot.TeleBot(BOT_TOKEN)

# ==================== KLAVIATURALAR ====================
def main_menu():
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(
        KeyboardButton("🤖 Botlarim"),
        KeyboardButton("🛒 Bot yaratish"),
        KeyboardButton("👤 Shaxsiy kabinet"),
        KeyboardButton("📢 Kanalimiz"),
        KeyboardButton("💬 Yordam"),
        KeyboardButton("💰 Hisob to'ldirish")
    )
    return markup

def bot_types_menu():
    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton(f"📥 Video yuklab oluvchi - {PRICES['video_downloader']:,} so‘m", callback_data="buy_video_downloader"),
        InlineKeyboardButton(f"🎨 AI rasm yasash - {PRICES['ai_image']:,} so‘m", callback_data="buy_ai_image"),
        InlineKeyboardButton(f"🎬 AI video yasash - {PRICES['ai_video']:,} so‘m", callback_data="buy_ai_video"),
        InlineKeyboardButton(f"💣 SMS bomber - {PRICES['sms_bomber']:,} so‘m", callback_data="buy_sms_bomber")
    )
    return markup

def back_button():
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("🔙 Orqaga", callback_data="back_to_menu"))
    return markup

# ==================== HANDLERLAR ====================
@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    
    # Referalni tekshirish
    referrer_id = None
    if len(message.text.split()) > 1:
        try:
            referrer_id = int(message.text.split()[1])
        except:
            pass
    
    bonus = add_user(user_id, username, first_name, referrer_id)
    
    welcome_text = f"""
<b>✨ Assalomu alaykum, {first_name}! ✨</b>

<i>VSF Hosting Bot-ga xush kelibsiz!</i>
<b>🎉 Eng zo‘r bot hosting xizmati!</b>

<b>📊 Sizning balansingiz: {get_user_balance(user_id):,} so‘m</b>

⚠️ <b>Bot yaratish uchun balans yetarli bo‘lishi kerak!</b>
    """
    
    if bonus > 0:
        welcome_text += f"\n\n🎁 Sizning referralingiz {bonus:,} so‘m bonus oldi!"
    
    bot.send_message(message.chat.id, welcome_text, parse_mode="HTML", reply_markup=main_menu())

@bot.message_handler(func=lambda message: message.text == "👤 Shaxsiy kabinet")
def profile(message):
    user_id = message.from_user.id
    balance = get_user_balance(user_id)
    premium = "✅ Ha" if is_premium(user_id) else "❌ Yo‘q"
    
    cursor.execute("SELECT referrer_id FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    referrer = row[0] if row and row[0] != 0 else "Yo‘q"
    
    cursor.execute("SELECT COUNT(*) FROM user_bots WHERE user_id = ?", (user_id,))
    bots_count = cursor.fetchone()[0]
    
    text = f"""
👤 <b>Shaxsiy kabinet</b>

🆔 <b>Chat ID:</b> <code>{user_id}</code>
💰 <b>Balans:</b> {balance:,} so‘m
💎 <b>Premium:</b> {premium}
🤖 <b>Botlar soni:</b> {bots_count}
👥 <b>Referral:</b> {referrer}

📌 <b>Referral havolangiz:</b>
<code>https://t.me/VSFHostingBot?start={user_id}</code>

✨ Har bir do‘stingiz start bossa +5000 so‘m!
    """
    
    bot.send_message(message.chat.id, text, parse_mode="HTML", reply_markup=main_menu())

@bot.message_handler(func=lambda message: message.text == "💰 Hisob to'ldirish")
def top_up(message):
    text = """
💰 <b>Hisob to‘ldirish</b>

Balansingizni to‘ldirish uchun admin bilan bog‘laning:

👨‍💻 <b>Admin:</b> @vsf911

💵 To‘lov amalga oshirilgandan so‘ng balansingiz avtomatik tarzda to‘ldiriladi!
    """
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📩 Adminga yozish", url="https://t.me/vsf911"))
    bot.send_message(message.chat.id, text, parse_mode="HTML", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == "💬 Yordam")
def help_command(message):
    text = """
❓ <b>Yordam</b>

<b>Bot yaratish:</b>
1. "Bot yaratish" tugmasini bosing
2. Kerakli bot turini tanlang
3. Balans yetarli bo‘lsa, @BotFather dan token olish bo‘yicha qo‘llanma olasiz
4. Token va chat ID yuboring
5. Bot avtomatik hosting qilinadi!

<b>Botlarim bo‘limi:</b>
• Yaratgan botlaringiz ro‘yxati
• Botlarni to‘xtatish/qayta ishga tushirish
• Botlarni o‘chirish

<b>Premium imkoniyatlari:</b>
• Cheksiz bot yaratish
• Qo‘shimcha balans
• Tezkor yordam

👨‍💻 <b>Admin:</b> @vsf911
📢 <b>Kanal:</b> @vsf_lvl
    """
    markup = InlineKeyboardMarkup()
    markup.add(
        InlineKeyboardButton("📢 Kanal", url="https://t.me/vsf_lvl"),
        InlineKeyboardButton("👨‍💻 Admin", url="https://t.me/vsf911")
    )
    bot.send_message(message.chat.id, text, parse_mode="HTML", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == "📢 Kanalimiz")
def channel(message):
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📢 Kanalga obuna bo‘lish", url="https://t.me/vsf_lvl"))
    bot.send_message(message.chat.id, f"📢 Bizning kanal: {CHANNEL_USERNAME}\n\nBot yangiliklari va yangi funksiyalar uchun obuna bo‘ling!", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == "🤖 Botlarim")
def my_bots(message):
    user_id = message.from_user.id
    bots = get_user_bots(user_id)
    
    if not bots:
        bot.send_message(message.chat.id, "❌ Siz hali hech qanday bot yaratmadingiz!\n\n🛒 Bot yaratish uchun 'Bot yaratish' tugmasini bosing.", reply_markup=main_menu())
        return
    
    for b in bots:
        bot_id, uid, bot_type, token, chat_id, bot_name, status, users_count, created_at = b
        
        status_emoji = "🟢" if status == "running" else "🔴"
        
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton(f"{'⏸' if status == 'running' else '▶️'} To‘xtatish" if status == "running" else "▶️ Ishga tushirish", callback_data=f"toggle_{bot_id}"),
            InlineKeyboardButton("🗑 O‘chirish", callback_data=f"delete_{bot_id}")
        )
        markup.add(InlineKeyboardButton("📊 Statistika", callback_data=f"stats_{bot_id}"))
        
        text = f"""
{status_emoji} <b>{bot_name}</b>

📌 <b>Tur:</b> {bot_type}
👥 <b>Foydalanuvchilar:</b> {users_count}
📅 <b>Yaratilgan:</b> {created_at[:10]}
⚡ <b>Holat:</b> {'Ishlayapti' if status == 'running' else 'To‘xtatilgan'}
        """
        bot.send_message(message.chat.id, text, parse_mode="HTML", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == "🛒 Bot yaratish")
def create_bot_menu(message):
    bot.send_message(message.chat.id, "🤖 <b>Bot turini tanlang:</b>", parse_mode="HTML", reply_markup=bot_types_menu())

# ==================== CALLBACK QUERY HANDLERLAR ====================
@bot.callback_query_handler(func=lambda call: call.data.startswith("buy_"))
def buy_bot(call):
    user_id = call.from_user.id
    bot_type = call.data.replace("buy_", "")
    price = PRICES.get(bot_type)
    balance = get_user_balance(user_id)
    
    if not price:
        bot.answer_callback_query(call.id, "❌ Bot topilmadi!")
        return
    
    if balance < price:
        text = f"""
❌ <b>Mablag‘ yetarli emas!</b>

💰 <b>Sizning balansingiz:</b> {balance:,} so‘m
💵 <b>Bot narxi:</b> {price:,} so‘m

📊 <b>Yetishmayotgan:</b> {price - balance:,} so‘m

💳 Hisobingizni to‘ldirish uchun admin bilan bog‘laning:
👨‍💻 @vsf911
        """
        markup = InlineKeyboardMarkup()
        markup.add(InlineKeyboardButton("📩 Adminga yozish", url="https://t.me/vsf911"))
        markup.add(InlineKeyboardButton("🔙 Orqaga", callback_data="back_to_menu"))
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=markup)
        return
    
    # Balans yetarli, bot yaratish jarayoni
    deduct_balance(user_id, price)
    
    # Qo‘llanma yuborish
    guide_text = f"""
✅ <b>To‘lov amalga oshirildi!</b>
💰 Hisobingizdan {price:,} so‘m yechildi.

<b>🤖 Bot yaratish uchun quyidagi qadamlarni bajaring:</b>

1️⃣ <b>@BotFather</b> ga o‘ting va <code>/newbot</code> buyrug‘ini yuboring

2️⃣ Bot uchun NOM va USERNAME yarating

3️⃣ Bot yaratilgandan keyin sizga <b>TOKEN</b> beriladi. Uni saqlab oling!

4️⃣ <b>Chat ID</b> olish uchun:
   • Yaratgan botingizga <code>/start</code> yuboring
   • So‘ng <code>https://api.telegram.org/bot[TOKEN]/getUpdates</code> ga o‘ting
   • <code>chat</code> -> <code>id</code> ni nusxalang

5️⃣ Quyidagi tugma orqali TOKEN va CHAT ID ni yuboring:
    """
    
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("📤 Token va Chat ID yuborish", callback_data=f"submit_token_{bot_type}"))
    markup.add(InlineKeyboardButton("🔙 Menyuga qaytish", callback_data="back_to_menu"))
    
    bot.edit_message_text(guide_text, call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.data.startswith("submit_token_"))
def submit_token(call):
    bot_type = call.data.replace("submit_token_", "")
    
    msg = bot.send_message(call.message.chat.id, 
        f"📝 <b>Token va Chat ID yuboring</b>\n\n"
        f"Format: <code>TOKEN|CHAT_ID</code>\n\n"
        f"<b>Misol:</b>\n<code>1234567890:ABCdefGHIjklMNOpqrsTUVwxyz|123456789</code>\n\n"
        f"⚠️ Ikkalasini <b>|</b> belgisi bilan ajrating!",
        parse_mode="HTML")
    
    bot.register_next_step_handler(msg, process_token, bot_type, call.message.chat.id, call.message.message_id)

def process_token(message, bot_type, original_chat_id, original_msg_id):
    user_id = message.from_user.id
    text = message.text.strip()
    
    if "|" not in text:
        bot.send_message(message.chat.id, "❌ Noto‘g‘ri format! Iltimos, TOKEN|CHAT_ID formatida yuboring.", reply_markup=main_menu())
        return
    
    token, chat_id = text.split("|", 1)
    token = token.strip()
    chat_id = chat_id.strip()
    
    # Token tekshirish
    try:
        test_bot = telebot.TeleBot(token)
        test_bot.get_me()
    except:
        bot.send_message(message.chat.id, "❌ Token noto‘g‘ri! Iltimos, to‘g‘ri token yuboring.", reply_markup=main_menu())
        return
    
    # Bot nomini olish
    try:
        test_bot = telebot.TeleBot(token)
        bot_info = test_bot.get_me()
        bot_name = bot_info.first_name
    except:
        bot_name = f"{bot_type}_bot"
    
    # Botni hosting qilish
    bot.send_message(message.chat.id, "⏳ Bot hosting qilinmoqda... Iltimos, kuting...")
    
    success, result = host_bot(bot_type, token, chat_id, user_id)
    
    if success:
        bot_id = add_user_bot(user_id, bot_type, token, chat_id, bot_name)
        update_bot_status(bot_id, "running")
        
        bot.send_message(message.chat.id, 
            f"✅ <b>Bot muvaffaqiyatli yaratildi va ishga tushirildi!</b>\n\n"
            f"🤖 <b>Bot nomi:</b> {bot_name}\n"
            f"📌 <b>Bot turi:</b> {bot_type}\n\n"
            f"⚡ Botni '🤖 Botlarim' bo‘limida boshqarishingiz mumkin.",
            parse_mode="HTML", reply_markup=main_menu())
    else:
        # Xatolik bo‘lsa, pulni qaytarish
        price = PRICES.get(bot_type, 0)
        if price > 0:
            if is_premium(user_id):
                cursor.execute("UPDATE premium_users SET balance = balance + ? WHERE user_id = ?", (price, user_id))
            else:
                cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (price, user_id))
            conn.commit()
        
        bot.send_message(message.chat.id, 
            f"❌ <b>Bot hosting qilishda xatolik!</b>\n\n"
            f"Xatolik: {result}\n\n"
            f"💸 Sizning {price:,} so‘mingiz qaytarildi.\n\n"
            f"👨‍💻 Admin bilan bog‘laning: @vsf911",
            parse_mode="HTML", reply_markup=main_menu())

@bot.callback_query_handler(func=lambda call: call.data.startswith("toggle_"))
def toggle_bot(call):
    bot_id = int(call.data.replace("toggle_", ""))
    user_id = call.from_user.id
    
    cursor.execute("SELECT status, user_id FROM user_bots WHERE id = ?", (bot_id,))
    row = cursor.fetchone()
    
    if not row or row[1] != user_id:
        bot.answer_callback_query(call.id, "❌ Bu bot sizga tegishli emas!")
        return
    
    current_status = row[0]
    new_status = "stopped" if current_status == "running" else "running"
    
    update_bot_status(bot_id, new_status)
    
    status_text = "🟢 ishga tushirildi" if new_status == "running" else "🔴 to‘xtatildi"
    bot.answer_callback_query(call.id, f"✅ Bot {status_text}!")
    
    # Callback xabarini yangilash
    my_bots(call.message)

@bot.callback_query_handler(func=lambda call: call.data.startswith("delete_"))
def delete_bot(call):
    bot_id = int(call.data.replace("delete_", ""))
    user_id = call.from_user.id
    
    cursor.execute("SELECT user_id FROM user_bots WHERE id = ?", (bot_id,))
    row = cursor.fetchone()
    
    if not row or row[0] != user_id:
        bot.answer_callback_query(call.id, "❌ Bu bot sizga tegishli emas!")
        return
    
    delete_user_bot(bot_id, user_id)
    bot.answer_callback_query(call.id, "🗑 Bot o‘chirildi!")
    my_bots(call.message)

@bot.callback_query_handler(func=lambda call: call.data.startswith("stats_"))
def bot_stats(call):
    bot_id = int(call.data.replace("stats_", ""))
    user_id = call.from_user.id
    
    cursor.execute("SELECT * FROM user_bots WHERE id = ? AND user_id = ?", (bot_id, user_id))
    row = cursor.fetchone()
    
    if not row:
        bot.answer_callback_query(call.id, "❌ Bot topilmadi!")
        return
    
    _, _, bot_type, token, chat_id, bot_name, status, users_count, created_at = row
    
    text = f"""
📊 <b>Bot statistikasi</b>

🤖 <b>Nomi:</b> {bot_name}
📌 <b>Tur:</b> {bot_type}
⚡ <b>Holat:</b> {'🟢 Ishlamoqda' if status == 'running' else '🔴 To‘xtatilgan'}
👥 <b>Foydalanuvchilar soni:</b> {users_count}
📅 <b>Yaratilgan sana:</b> {created_at[:10]}
🆔 <b>Token:</b> <code>{token[:20]}...</code>
    """
    
    bot.answer_callback_query(call.id)
    bot.send_message(call.message.chat.id, text, parse_mode="HTML")

@bot.callback_query_handler(func=lambda call: call.data == "back_to_menu")
def back_to_menu(call):
    bot.edit_message_reply_markup(call.message.chat.id, call.message.message_id, reply_markup=None)
    bot.send_message(call.message.chat.id, "🏠 <b>Asosiy menyu</b>", parse_mode="HTML", reply_markup=main_menu())

# ==================== ADMIN PANEL ====================
@bot.message_handler(func=lambda message: message.from_user.id == ADMIN_ID and message.text == "/admin")
def admin_panel(message):
    if message.from_user.id != ADMIN_ID:
        return
    
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM user_bots")
    total_bots = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM premium_users")
    premium_count = cursor.fetchone()[0]
    
    text = f"""
👨‍💻 <b>Admin Panel</b>

📊 <b>Statistika:</b>
• 👥 Foydalanuvchilar: {total_users}
• 🤖 Botlar: {total_bots}
• 💎 Premium: {premium_count}

<b>Premium user qo‘shish:</b>
/premium_user ID BALANS

<b>Bot narxlarini o‘zgartirish:</b>
/set_price video_downloader 35000
    """
    
    markup = InlineKeyboardMarkup(row_width=1)
    markup.add(
        InlineKeyboardButton("➕ Premium user qo‘shish", callback_data="admin_add_premium"),
        InlineKeyboardButton("📊 Premium userlar", callback_data="admin_premium_list")
    )
    
    bot.send_message(message.chat.id, text, parse_mode="HTML", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: call.from_user.id == ADMIN_ID and call.data == "admin_add_premium")
def admin_add_premium(call):
    msg = bot.send_message(call.message.chat.id, "➕ <b>Premium user qo‘shish</b>\n\nUser ID va balansni yuboring:\n<code>ID BALANS</code>\n\nMisol: <code>123456789 100000</code>", parse_mode="HTML")
    bot.register_next_step_handler(msg, process_add_premium)

def process_add_premium(message):
    if message.from_user.id != ADMIN_ID:
        return
    
    try:
        user_id, balance = message.text.strip().split()
        user_id = int(user_id)
        balance = int(balance)
        
        cursor.execute('''
            INSERT OR REPLACE INTO premium_users (user_id, balance, added_by, added_at)
            VALUES (?, ?, ?, ?)
        ''', (user_id, balance, ADMIN_ID, datetime.now().isoformat()))
        conn.commit()
        
        bot.send_message(message.chat.id, f"✅ Premium user qo‘shildi!\n🆔 {user_id}\n💰 Balans: {balance:,} so‘m")
        
        try:
            bot.send_message(user_id, f"🎉 Siz <b>premium user</b> bo‘ldingiz!\n💰 Hisobingizga {balance:,} so‘m qo‘shildi!", parse_mode="HTML")
        except:
            pass
    except:
        bot.send_message(message.chat.id, "❌ Xato format! Iltimos: <code>ID BALANS</code>")

# ==================== BOTNI ISHGA TUSHIRISH ====================
os.makedirs("hosted_bots", exist_ok=True)

print("🚀 VSF Hosting Bot ishga tushdi!")
print(f"🤖 Bot token: {BOT_TOKEN[:20]}...")
print(f"👨‍💻 Admin ID: {ADMIN_ID}")
print("="*40)

bot.infinity_polling(timeout=60)
```