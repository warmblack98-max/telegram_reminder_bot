from telegram import Update, BotCommand
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
import asyncio

# Планировщик
scheduler = BackgroundScheduler()
scheduler.start()

# Храним напоминания: chat_id -> список словарей с {text, time}
user_tasks = {}

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я бот-планировщик.\n"
        "Добавить напоминание: /reminder год месяц день час:минута фраза текст_напоминания\n"
        "Посмотреть все напоминания: /list\n"
        "Удалить напоминание: /delete номер_напоминания"
    )

# Команда /reminder
async def reminder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        parts = update.message.text.split(maxsplit=5)
        if len(parts) < 5:
            await update.message.reply_text(
                "Ошибка! Используй формат:\n/reminder год месяц день час:минута фраза текст_напоминания"
            )
            return

        year = int(parts[1])
        month = int(parts[2])
        day = int(parts[3])
        time_str = parts[4]  # формат HH:MM
        text = parts[5]

        hour, minute = map(int, time_str.split(":"))
        remind_time = datetime(year, month, day, hour, minute)
        chat_id = update.effective_chat.id

        # Функция для отправки напоминания
        async def send_reminder():
            await context.bot.send_message(chat_id=chat_id, text=f"Напоминание: {text}")

        # Добавляем задачу в планировщик
        scheduler.add_job(send_reminder, 'date', run_date=remind_time)

        # Сохраняем напоминание
        if chat_id not in user_tasks:
            user_tasks[chat_id] = []
        user_tasks[chat_id].append({
            "text": text,
            "time": remind_time
        })

        await update.message.reply_text(f"Напоминание добавлено на {remind_time}")

    except Exception:
        await update.message.reply_text(
            "Ошибка при добавлении! Проверь формат:\n/reminder год месяц день час:минута фраза текст_напоминания"
        )

# Команда /list
async def list_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if chat_id not in user_tasks or len(user_tasks[chat_id]) == 0:
        await update.message.reply_text("У вас нет активных напоминаний.")
        return

    msg = "Ваши напоминания:\n"
    for i, task in enumerate(user_tasks[chat_id], start=1):
        msg += f"{i}. {task['time']} | {task['text']}\n"
    await update.message.reply_text(msg)

# Команда /delete
async def delete_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if len(context.args) != 1:
        await update.message.reply_text("Используй: /delete номер_напоминания")
        return

    try:
        index = int(context.args[0]) - 1
        if chat_id in user_tasks and 0 <= index < len(user_tasks[chat_id]):
            removed = user_tasks[chat_id].pop(index)
            await update.message.reply_text(f"Удалено напоминание: {removed['text']} на {removed['time']}")
        else:
            await update.message.reply_text("Напоминание не найдено.")
    except Exception:
        await update.message.reply_text("Ошибка! Убедитесь, что вы ввели корректный номер напоминания.")

# Функция для установки автоподсказки команд
async def set_commands(app):
    commands = [
        BotCommand("start", "Запустить бота"),
        BotCommand("reminder", "Добавить напоминание"),
        BotCommand("list", "Список ваших напоминаний"),
        BotCommand("delete", "Удалить напоминание")
    ]
    await app.bot.set_my_commands(commands)

# Запуск бота
if __name__ == '__main__':
    TOKEN = "8392734627:AAHmw6qyq1l69dlIdgnuq24bhRwp2d7d1Ig"
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reminder", reminder))
    app.add_handler(CommandHandler("list", list_tasks))
    app.add_handler(CommandHandler("delete", delete_task))

    # Устанавливаем автоподсказку команд
    asyncio.run(set_commands(app))

    print("Бот запущен...")
    app.run_polling()
