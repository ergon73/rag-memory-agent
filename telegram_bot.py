#!/usr/bin/env python3
"""
Telegram бот для RAG-агента
"""

import os
import time
from telegram import Update
from telegram.ext import (
    Application, 
    CommandHandler, 
    MessageHandler, 
    filters, 
    ContextTypes
)
from dotenv import load_dotenv
from rag_agent import RAGAgent
from logger_config import setup_logger, log_operation, log_error, log_performance

# Настройка логирования
logger = setup_logger("telegram_bot")

# Глобальный агент
load_dotenv()
try:
    agent = RAGAgent()
    logger.info("RAG-агент инициализирован для Telegram бота")
except Exception as e:
    logger.error(f"Ошибка инициализации агента: {e}", exc_info=True)
    raise


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user_id = update.effective_user.id
    username = update.effective_user.username or "Unknown"
    log_operation(logger, "Команда /start", user_id=user_id, username=username)
    
    await update.message.reply_text(
        "👋 Привет! Я RAG-агент с памятью.\n\n"
        "Команды:\n"
        "/start - это сообщение\n"
        "/add_url <ссылка> - добавить страницу в базу знаний\n"
        "/search <запрос> - поиск в базе\n\n"
        "Или просто напиши вопрос!"
    )


async def add_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /add_url"""
    user_id = update.effective_user.id
    username = update.effective_user.username or "Unknown"
    
    if not context.args:
        logger.warning(f"Команда /add_url без URL от пользователя {user_id} ({username})")
        await update.message.reply_text("❌ Укажи URL: /add_url https://example.com")
        return
    
    url = context.args[0]
    log_operation(logger, "Обработка URL", user_id=user_id, username=username, url=url)
    await update.message.reply_text(f"⏳ Обрабатываю URL: {url}")
    
    try:
        start_time = time.time()
        result = agent.process_url(url)
        duration = time.time() - start_time
        log_performance(logger, "Обработка URL", duration, user_id=user_id, url=url)
        logger.info(f"URL обработан успешно: {result}")
        await update.message.reply_text(result)
    except Exception as e:
        log_error(logger, "Обработка URL", e, user_id=user_id, url=url)
        await update.message.reply_text(f"❌ Ошибка при обработке URL: {str(e)}")


async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /search"""
    user_id = update.effective_user.id
    username = update.effective_user.username or "Unknown"
    
    if not context.args:
        logger.warning(f"Команда /search без запроса от пользователя {user_id} ({username})")
        await update.message.reply_text("❌ Укажи запрос: /search Что такое Python?")
        return
    
    query = " ".join(context.args)
    log_operation(logger, "Поиск в базе", user_id=user_id, username=username, query=query)
    await update.message.reply_text(f"🔍 Ищу: {query}")
    
    try:
        start_time = time.time()
        response = agent.run(query)
        duration = time.time() - start_time
        log_performance(logger, "Поиск в базе", duration, user_id=user_id, 
                       query=query, response_length=len(response))
        logger.info(f"Поиск выполнен, длина ответа: {len(response)} символов")
        await update.message.reply_text(response)
    except Exception as e:
        log_error(logger, "Поиск в базе", e, user_id=user_id, query=query)
        await update.message.reply_text(f"❌ Ошибка при поиске: {str(e)}")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик обычных сообщений"""
    user_id = update.effective_user.id
    username = update.effective_user.username or "Unknown"
    user_message = update.message.text
    
    # Проверка на URL в сообщении
    if user_message.startswith("http"):
        await add_url(update, context)
        return
    
    # Обычный запрос к агенту
    log_operation(logger, "RAG-запрос", user_id=user_id, username=username, query=user_message)
    await update.message.reply_text("💭 Думаю...")
    
    try:
        start_time = time.time()
        response = agent.run(user_message)
        duration = time.time() - start_time
        log_performance(logger, "RAG-запрос", duration, user_id=user_id,
                       query=user_message, response_length=len(response))
        logger.info(f"RAG-запрос обработан, длина ответа: {len(response)} символов")
        await update.message.reply_text(response)
    except Exception as e:
        log_error(logger, "RAG-запрос", e, user_id=user_id, query=user_message)
        await update.message.reply_text(f"❌ Ошибка при обработке запроса: {str(e)}")


def main():
    """Запуск бота"""
    logger.info("="*60)
    logger.info("ЗАПУСК TELEGRAM БОТА")
    logger.info("="*60)
    
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN не найден в .env")
        print("❌ TELEGRAM_BOT_TOKEN не найден в .env")
        return
    
    try:
        app = Application.builder().token(token).build()
        
        # Регистрация обработчиков
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("add_url", add_url))
        app.add_handler(CommandHandler("search", search))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        
        logger.info("Бот успешно инициализирован, запуск polling...")
        print("🤖 Бот запущен...")
        app.run_polling()
    except Exception as e:
        log_error(logger, "Запуск бота", e)
        raise


if __name__ == "__main__":
    main()

