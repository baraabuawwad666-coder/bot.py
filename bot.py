import logging
from datetime import datetime, timedelta, time
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# ------------------ الإعدادات ------------------
BOT_TOKEN = "8514067790:AAH9yHoDeFmqbmtQDiIImNlkbB6pjXCCU6I"
CHANNEL_ID = "@rdhtdrth"  # مثال: @mychannel أو -1001234567890
COOLDOWN_MINUTES = 10

# وقت الحظر اليومي (فترة النوم)
SLEEP_START_HOUR = 4    # 4:00 صباحاً
SLEEP_END_HOUR = 12     # 12:00 ظهراً
# ------------------------------------------------

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# متغير لتخزين وقت انتهاء التبريد
cooldown_until = None

def is_sleep_time(now: datetime) -> bool:
    """تتحقق إذا كان الوقت الحالي ضمن فترة النوم (4 صباحاً إلى 12 ظهراً)"""
    current_time = now.time()
    start = time(SLEEP_START_HOUR, 0)
    end = time(SLEEP_END_HOUR, 0)
    return start <= current_time < end

async def handle_channel_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global cooldown_until
    message = update.channel_post

    if not message or not message.from_user:
        return

    now = datetime.now()
    admin_name = message.from_user.full_name

    # 1️⃣ فحص فترة النوم أولاً
    if is_sleep_time(now):
        try:
            await message.delete()
            logger.info(f"🌙 فترة النوم: حذفت رسالة {admin_name} (الساعة {now.time()})")
        except Exception as e:
            logger.error(f"❌ فشل الحذف: {e}")
        return

    # 2️⃣ فحص التبريد العادي
    if cooldown_until and now < cooldown_until:
        try:
            await message.delete()
            remaining = (cooldown_until - now).seconds // 60
            logger.info(f"🚫 تبريد: حذفت رسالة {admin_name} - باقي {remaining} دقيقة")
        except Exception as e:
            logger.error(f"❌ فشل الحذف: {e}")
        return

    # 3️⃣ السماح بالرسالة وبدء تبريد جديد
    cooldown_until = now + timedelta(minutes=COOLDOWN_MINUTES)
    logger.info(f"✅ رسالة جديدة من {admin_name} مسموح بها. التبريد حتى {cooldown_until}")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.Chat(chat_id=CHANNEL_ID), handle_channel_post))
    logger.info("🚀 البوت يعمل بنجاح...")
    app.run_polling()

if __name__ == "__main__":
    main()