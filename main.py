import asyncio
import os
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command

# Твои данные
TOKEN = "8365892444:AAFwgdo8tobW0lGeLwaygb6Gj9Yl8ZNzsWI"
ADMIN_ID = 5993594548
BAN_FILE = "banned_users.txt"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- СИСТЕМА БАНА ---
def get_banned():
    if not os.path.exists(BAN_FILE): return set()
    with open(BAN_FILE, "r") as f:
        return set(line.strip() for line in f if line.strip())

def ban_user(user_id):
    banned = get_banned()
    if str(user_id) not in banned:
        with open(BAN_FILE, "a") as f:
            f.write(f"{user_id}\n")

def unban_user(user_id):
    banned = get_banned()
    uid_str = str(user_id)
    if uid_str in banned:
        banned.remove(uid_str)
        with open(BAN_FILE, "w") as f:
            for uid in banned:
                f.write(f"{uid}\n")
        return True
    return False

# --- КОМАНДЫ АДМИНА ---
@dp.message(Command("ban"), F.from_user.id == ADMIN_ID, F.reply_to_message)
async def cmd_ban(message: types.Message):
    source = message.reply_to_message.text or message.reply_to_message.caption or ""
    if "ID: " in source:
        uid = source.split("ID: ")[-1].strip()
        ban_user(uid)
        await message.answer(f"🚫 Пользователь {uid} заблокирован.")

@dp.message(Command("unban"), F.from_user.id == ADMIN_ID, F.reply_to_message)
async def cmd_unban(message: types.Message):
    source = message.reply_to_message.text or message.reply_to_message.caption or ""
    if "ID: " in source:
        uid = source.split("ID: ")[-1].strip()
        if unban_user(uid):
            await message.answer(f"✅ Пользователь {uid} разблокирован.")

# --- ПЕРЕСЫЛКА СООБЩЕНИЙ ---
@dp.message(F.chat.type == "private", F.from_user.id != ADMIN_ID)
async def handle_user_msg(message: types.Message):
    if str(message.from_user.id) in get_banned():
        return

    # Тэг с Именем и ID для админа
    tag = f"\n\n👤 Имя: {message.from_user.full_name}\n👉 ID: {message.from_user.id}"
    
    if message.text == "/start":
        await message.answer("👋 Привет! Напишите ваш вопрос, я передам его админу.")
        await bot.send_message(ADMIN_ID, f"🆕 Новый контакт!{tag}")
    else:
        try:
            if message.text:
                await bot.send_message(ADMIN_ID, message.text + tag)
            else:
                new_caption = (message.caption or "") + tag
                await message.copy_to(ADMIN_ID, caption=new_caption)
        except Exception as e:
            print(f"Ошибка пересылки: {e}")

# --- ОТВЕТ АДМИНА ---
@dp.message(F.chat.type == "private", F.from_user.id == ADMIN_ID, F.reply_to_message)
async def admin_reply(message: types.Message):
    if message.text and message.text.startswith("/"): return
    
    source = message.reply_to_message.text or message.reply_to_message.caption or ""
    if "ID: " in source:
        try:
            target_id = source.split("ID: ")[-1].strip()
            await message.copy_to(chat_id=target_id)
            await message.answer("✅ Отправлено")
        except:
            await message.answer("❌ Ошибка отправки (возможно, бот в блоке).")

async def main():
    print("🚀 Бот запущен! Имя и ID теперь подписываются.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
