import asyncio
from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.filters import Filter

api_id = 25938624
api_hash = "d1b7bf4ba8a1231ea101c61bb5409d04"
session_name = "myselfbot8"

app = Client(session_name, api_id=api_id, api_hash=api_hash)

sudo_users = [6176889582]
main_admin = 6176889582

class SudoFilter(Filter):
    def __init__(self, sudo_ids):
        self.sudo_ids = sudo_ids

    async def __call__(self, client, message):
        return message.from_user and message.from_user.id in self.sudo_ids

sudo_filter = SudoFilter(sudo_users)

messages = []
sending = False
repeat = False
interval = 3
target_chat = "me"
mention_user_ids = []

def command(cmd):
    return filters.command(cmd, prefixes="")  # بدون پیشوند

@app.on_message((filters.me | sudo_filter) & command("add"))
async def add_message(_, message: Message):
    try:
        _, text = message.text.split(" ", 1)
        messages.append(text)
        await message.reply(f"✅ پیام اضافه شد:\n`{text}`")
    except:
        await message.reply("❌ استفاده صحیح: `add پیام`")

@app.on_message((filters.me | sudo_filter) & command("remove"))
async def remove_message(_, message: Message):
    try:
        _, index = message.text.split()
        removed = messages.pop(int(index) - 1)
        await message.reply(f"🗑️ حذف شد:\n`{removed}`")
    except:
        await message.reply("❌ استفاده صحیح: `remove شماره`")

@app.on_message((filters.me | sudo_filter) & command("edit"))
async def edit_message(_, message: Message):
    try:
        _, index, new_text = message.text.split(" ", 2)
        messages[int(index) - 1] = new_text
        await message.reply(f"✏️ ویرایش شد:\n`{new_text}`")
    except:
        await message.reply("❌ استفاده صحیح: `edit شماره پیام جدید`")

@app.on_message((filters.me | sudo_filter) & command("list"))
async def list_messages(_, message: Message):
    if not messages:
        await message.reply("📭 لیست پیام‌ها خالی است.")
    else:
        output = "\n".join([f"{i+1}. `{m}`" for i, m in enumerate(messages)])
        mention_info = f"\n👤 آی‌دی‌های تگ‌شونده:\n" + "\n".join([f"`{uid}`" for uid in mention_user_ids]) if mention_user_ids else ""
        await message.reply(f"📋 پیام‌ها:\n{output}{mention_info}")

@app.on_message((filters.me | sudo_filter) & command("clear"))
async def clear_messages(_, message: Message):
    messages.clear()
    await message.reply("🧹 همه پیام‌ها پاک شدند.")

@app.on_message((filters.me | sudo_filter) & command("settime"))
async def set_interval(_, message: Message):
    global interval
    try:
        _, sec = message.text.split()
        interval = float(sec)
        await message.reply(f"⏱️ فاصله تنظیم شد به `{interval}` ثانیه")
    except:
        await message.reply("❌ استفاده صحیح: `settime 3`")

@app.on_message((filters.me | sudo_filter) & command("set_target_id"))
async def set_target_by_id(_, message: Message):
    global target_chat
    try:
        _, chat_id = message.text.split()
        target_chat = int(chat_id)
        await message.reply(f"🎯 مقصد تنظیم شد با آی‌دی: `{target_chat}`")
    except:
        await message.reply("❌ استفاده صحیح: `set_target_id 123456789`")

@app.on_message((filters.me | sudo_filter) & command("setgp"))
async def set_target_username(_, message: Message):
    global target_chat
    try:
        _, username = message.text.split()
        target_chat = username
        await message.reply(f"🎯 مقصد تنظیم شد: `{target_chat}`")
    except:
        await message.reply("❌ استفاده صحیح: `setgp @username`")

@app.on_message((filters.me | sudo_filter) & command("repeat"))
async def toggle_repeat(_, message: Message):
    global repeat
    try:
        _, status = message.text.split()
        if status.lower() == "on":
            repeat = True
            await message.reply("🔁 تکرار فعال شد.")
        elif status.lower() == "off":
            repeat = False
            await message.reply("⛔ تکرار غیرفعال شد.")
        else:
            raise ValueError()
    except:
        await message.reply("❌ استفاده صحیح: `repeat on/off`")

@app.on_message((filters.me | sudo_filter) & command("start"))
async def start_sending(_, message: Message):
    global sending
    if not messages:
        await message.reply("❌ لیست پیام‌ها خالی است.")
        return
    if sending:
        await message.reply("⏳ در حال ارسال هستی!")
        return

    reply_to_msg_id = None
    mention_text = ""

    if message.reply_to_message:
        reply_to_msg_id = message.reply_to_message.id
        mention_text = ""
    elif mention_user_ids:
        mention_text = " ".join([f"[⸙](tg://user?id={uid})" for uid in mention_user_ids])

    sending = True
    await message.reply(f"🚀 شروع ارسال به `{target_chat}` با فاصله `{interval}` ثانیه")

    while sending:
        for msg in messages:
            if not sending:
                break
            send_text = f"{mention_text}\n\n{msg}" if mention_text else msg
            await app.send_message(
                chat_id=target_chat,
                text=send_text,
                reply_to_message_id=reply_to_msg_id if reply_to_msg_id else None
            )
            await asyncio.sleep(interval)
        if not repeat:
            break

    sending = False

@app.on_message((filters.me | sudo_filter) & command("stop"))
async def stop_sending(_, message: Message):
    global sending
    sending = False
    await message.reply("🛑 ارسال متوقف شد.")

@app.on_message((filters.me | sudo_filter) & command("tags"))
async def set_mention_id(_, message: Message):
    global mention_user_ids
    if message.reply_to_message:
        uid = message.reply_to_message.from_user.id
        if uid not in mention_user_ids:
            mention_user_ids.append(uid)
            await message.reply(f"🔗 کاربر ریپلای‌شده اضافه شد: `{uid}`")
        else:
            await message.reply(f"⚠️ این آی‌دی قبلاً اضافه شده: `{uid}`")
    else:
        try:
            parts = message.text.split()[1:]
            new_ids = [int(uid) for uid in parts]
            added = []
            for uid in new_ids:
                if uid not in mention_user_ids:
                    mention_user_ids.append(uid)
                    added.append(uid)
            if added:
                await message.reply(f"➕ آی‌دی‌ها اضافه شدند:\n" + "\n".join([f"`{i}`" for i in added]))
            else:
                await message.reply("⚠️ هیچ آی‌دی جدیدی اضافه نشد.")
        except:
            await message.reply("❌ استفاده صحیح: `tags 123 456` یا با ریپلای")

@app.on_message((filters.me | sudo_filter) & command("clear_mention_id"))
async def clear_mention_id(_, message: Message):
    global mention_user_ids
    mention_user_ids.clear()
    await message.reply("🧼 آی‌دی‌های تگ پاک شدند.")

@app.on_message((filters.me | sudo_filter) & command("id"))
async def get_chat_id(_, message: Message):
    await message.reply(f"🆔 آی‌دی عددی این چت:\n`{message.chat.id}`")

@app.on_message((filters.me | sudo_filter) & command("get_user_id"))
async def get_user_id(_, message: Message):
    if message.reply_to_message:
        user = message.reply_to_message.from_user
        await message.reply(f"👤 نام: `{user.first_name}`\n🆔 آی‌دی: `{user.id}`\n🔗 یوزرنیم: @{user.username if user.username else '—'}")
    else:
        await message.reply("❌ لطفاً به پیام کاربر reply بده.")

@app.on_message((filters.me | sudo_filter) & command("add_profile"))
async def change_profile_photo(_, message: Message):
    if message.reply_to_message and message.reply_to_message.photo:
        try:
            photo = await message.reply_to_message.download()
            await app.set_profile_photo(photo=photo)
            await message.reply("✅ عکس پروفایل با موفقیت تغییر کرد.")
        except Exception as e:
            await message.reply(f"❌ خطا در تغییر پروفایل: `{e}`")
    else:
        await message.reply("❌ لطفاً به یک عکس ریپلای کنید.")

@app.on_message((filters.me | sudo_filter) & command("alldelprofile"))
async def delete_all_profile_photos(_, message: Message):
    try:
        photos = await app.get_profile_photos("me")
        if not photos:
            await message.reply("❌ هیچ عکسی برای حذف وجود ندارد.")
            return
        count = 0
        for photo in photos:
            await app.delete_profile_photos(photo.file_id)
            count += 1
        await message.reply(f"🗑️ {count} عکس پروفایل حذف شد.")
    except Exception as e:
        await message.reply(f"❌ خطا در حذف عکس‌ها:\n`{e}`")

@app.on_message((filters.me | sudo_filter) & command("bio"))
async def set_bio(_, message: Message):
    try:
        _, new_bio = message.text.split(" ", 1)
        await app.update_profile(bio=new_bio)
        await message.reply("✅ بیوگرافی با موفقیت تنظیم شد.")
    except:
        await message.reply("❌ استفاده صحیح: `bio متن جدید بیو`")

@app.on_message((filters.me | sudo_filter) & command("addname"))
async def change_name(_, message: Message):
    try:
        _, new_name = message.text.split(" ", 1)
        await app.update_profile(first_name=new_name)
        await message.reply(f"✅ نام با موفقیت به `{new_name}` تغییر کرد.")
    except:
        await message.reply("❌ استفاده صحیح: `addname نام جدید`")

@app.on_message((filters.me | sudo_filter) & command("join"))
async def join_chat(_, message: Message):
    try:
        _, chat = message.text.split()
        await app.join_chat(chat)
        await message.reply(f"✅ با موفقیت وارد `{chat}` شدم.")
    except Exception as e:
        await message.reply(f"❌ خطا در ورود:\n`{e}`")

@app.on_message((filters.me | sudo_filter) & command("leave"))
async def leave_chat(_, message: Message):
    try:
        _, chat = message.text.split()
        await app.leave_chat(chat)
        await message.reply(f"🚪 از `{chat}` خارج شدم.")
    except Exception as e:
        await message.reply(f"❌ خطا در خروج:\n`{e}`")

@app.on_message((filters.me | sudo_filter) & command("admin"))
async def add_sudo(_, message: Message):
    global sudo_users
    try:
        if message.from_user.id != main_admin:
            await message.reply("❌ فقط ادمین اصلی اجازه دارد مدیر جدید اضافه کند.")
            return
        _, uid = message.text.split()
        uid = int(uid)
        if uid not in sudo_users:
            sudo_users.append(uid)
            await message.reply(f"✅ آی‌دی `{uid}` به لیست مدیران اضافه شد.")
        else:
            await message.reply("⚠️ این آی‌دی قبلاً در لیست هست.")
    except:
        await message.reply("❌ استفاده صحیح: `admin 123456789`")

@app.on_message((filters.me | sudo_filter) & command("deladmin"))
async def remove_sudo(_, message: Message):
    global sudo_users
    try:
        if message.from_user.id != main_admin:
            await message.reply("❌ فقط ادمین اصلی اجازه دارد مدیر حذف کند.")
            return
        _, uid = message.text.split()
        uid = int(uid)
        if uid in sudo_users:
            sudo_users.remove(uid)
            await message.reply(f"🗑️ آی‌دی `{uid}` حذف شد.")
        else:
            await message.reply("⚠️ این آی‌دی در لیست نیست.")
    except:
        await message.reply("❌ استفاده صحیح: `deladmin 123456789`")

@app.on_message((filters.me | sudo_filter) & command("listadmin"))
async def list_sudo(_, message: Message):
    if sudo_users:
        await message.reply("👮‍♂️ لیست مدیران:\n" + "\n".join([f"• `{uid}`" for uid in sudo_users]))
    else:
        await message.reply("❌ لیست مدیران خالی است.")

@app.on_message((filters.me | sudo_filter) & filters.text)
async def smart_reply(_, message: Message):
    text = message.text.lower()
    if text in ["help", "راهنما"]:
        await message.reply(get_help_text())
    elif text in ["start", "شروع"]:
        await start_sending(_, message)
    elif text in ["stop", "توقف"]:
        await stop_sending(_, message)
    elif text in ["bot", "ربات"]:
        await message.reply("🌱 O N L I N E")

def get_help_text():
    return """
**📘 راهنمای اتکر Hesi :**

✅ **مدیریت پیام‌ها:**
- `add پیام` ➜ افزودن پیام جدید
- `remove 2` ➜ حذف پیام شماره ۲
- `edit 1 پیام جدید` ➜ ویرایش پیام ۱
- `list` ➜ مشاهده لیست پیام‌ها
- `clear` ➜ پاک‌سازی تمام پیام‌ها

🚀 **کنترل ارسال:**
- `start` یا `شروع` ➜ آغاز ارسال خودکار
- `stop` یا `توقف` ➜ توقف ارسال
- `settime 3` ➜ تنظیم فاصله (برحسب ثانیه)
- `repeat on/off` ➜ فعال/غیرفعال کردن تکرار
- `setgp @username` ➜ تعیین مقصد با یوزرنیم
- `set_target_id 123456` ➜ تعیین مقصد با آی‌دی عددی

🔗 **تگ کردن افراد:**
- `tags 123456 78910` ➜ تگ کردن چند کاربر با آی‌دی
- (ریپلای روی پیام کاربر نیز پشتیبانی می‌شود)
- `clear_mention_id` ➜ حذف همه آی‌دی‌های تگ

🖼️ **تنظیمات پروفایل:**
- `add_profile` ➜ تغییر عکس پروفایل (با ریپلای روی عکس)
- `alldelprofile` ➜ حذف تمام عکس‌های پروفایل
- `addname نام` ➜ تغییر نام اکانت
- `bio متن بیو` ➜ تنظیم بیوگرافی اکانت

👥 **مدیریت گروه و کانال:**
- `join @channel` ➜ پیوستن به کانال/گروه
- `leave @channel` ➜ خروج از کانال/گروه

👮‍♂️ **مدیریت مدیرها (SUDO):**
- `admin 123456` ➜ افزودن مدیر جدید (فقط ادمین اصلی)
- `deladmin 123456` ➜ حذف مدیر (فقط ادمین اصلی)
- `listadmin` ➜ لیست تمام مدیران

🔍 **ابزارهای مفید:**
- `id` ➜ دریافت آی‌دی عددی چت
- `get_user_id` ➜ دریافت آی‌دی کاربر با ریپلای
"""

app.run()