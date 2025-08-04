from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from db import init_db, add_to_waiting, remove_from_waiting, get_waiting_user, create_chat, get_partner, end_chat

init_db()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("سلام! برای شروع چت ناشناس دستور /search رو بزن.")

async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    partner_id = get_partner(user_id)

    if partner_id:
        await update.message.reply_text("شما در حال حاضر در یک چت هستید.")
        return

    partner = get_waiting_user(user_id)
    if partner:
        remove_from_waiting(partner)
        create_chat(user_id, partner)
        await context.bot.send_message(user_id, "✅ شما به یک نفر متصل شدید! پیام بفرستید.")
        await context.bot.send_message(partner, "✅ شما به یک نفر متصل شدید! پیام بفرستید.")
    else:
        add_to_waiting(user_id)
        await update.message.reply_text("🔍 منتظر یک نفر دیگر برای چت هستید...")

async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    partner = end_chat(user_id)
    remove_from_waiting(user_id)

    if partner:
        await context.bot.send_message(partner, "❌ طرف مقابل چت را ترک کرد.")
        await update.message.reply_text("شما چت را ترک کردید.")
    else:
        await update.message.reply_text("از صف یا چت خارج شدید.")

async def forward_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    partner = get_partner(user_id)

    if partner:
        if update.message.text:
            await context.bot.send_message(partner, update.message.text)
        elif update.message.photo:
            await context.bot.send_photo(partner, update.message.photo[-1].file_id)
        elif update.message.voice:
            await context.bot.send_voice(partner, update.message.voice.file_id)
        else:
            await update.message.reply_text("نوع پیام پشتیبانی نمی‌شود.")
    else:
        await update.message.reply_text("برای شروع چت از /search استفاده کن.")

if __name__ == '__main__':
    app = ApplicationBuilder().token("8385866019:AAFHUVmCuX5l52k23-_VOvFBCG95TJwfcfY").build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("search", search))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, forward_message))

    print("ربات آماده است...")
    app.run_polling()
