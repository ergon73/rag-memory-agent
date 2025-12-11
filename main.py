#!/usr/bin/env python3
"""
Тестовый скрипт для проверки RAG-агента
"""

import time
from rag_agent import RAGAgent
from logger_config import setup_logger, log_operation, log_error, log_performance

# Настройка логирования
logger = setup_logger("main_test")


def main():
    """Основная функция для тестирования"""
    start_time = time.time()
    logger.info("="*60)
    logger.info("НАЧАЛО ТЕСТИРОВАНИЯ RAG-АГЕНТА")
    logger.info("="*60)
    
    try:
        # Создание агента
        logger.info("Инициализация RAG-агента...")
        init_start = time.time()
        agent = RAGAgent()
        log_performance(logger, "Инициализация агента", time.time() - init_start)
        logger.info("RAG-агент успешно инициализирован")
        
        # Тест 1: Проверка подключения к Pinecone
        logger.info("-" * 60)
        logger.info("TEST 1: Проверка подключения к Pinecone")
        test_start = time.time()
        test_results = agent.vectorstore.similarity_search("test", k=1)
        log_performance(logger, "Поиск в Pinecone", time.time() - test_start, 
                       found_documents=len(test_results))
        logger.info(f"Результат: {len(test_results)} документов найдено")
        
        # Тест 2: Добавление URL (опционально)
        logger.info("-" * 60)
        logger.info("TEST 2: Обработка тестового URL")
        logger.info("Для добавления URL раскомментируй строки в коде")
        # Раскомментируй для добавления URL:
        # url_start = time.time()
        # result = agent.process_url('https://ru.wikipedia.org/wiki/Python')
        # log_performance(logger, "Обработка URL", time.time() - url_start)
        # logger.info(result)
        
        # Тест 3: Поиск в базе знаний
        logger.info("-" * 60)
        logger.info("TEST 3: Поиск в базе знаний")
        search_start = time.time()
        query = "Что такое Python?"
        search_results = agent.vectorstore.similarity_search(query, k=3)
        log_performance(logger, "Поиск в базе знаний", time.time() - search_start,
                       query=query, found_documents=len(search_results))
        logger.info(f"Найдено документов: {len(search_results)}")
        if search_results:
            logger.debug(f"Первый результат: {search_results[0].page_content[:200]}...")
        
        # Тест 4: Запрос к агенту с использованием базы знаний
        logger.info("-" * 60)
        logger.info("TEST 4: Запрос к агенту (с использованием базы знаний)")
        rag_start = time.time()
        rag_query = "Что такое Python? Расскажи кратко"
        response = agent.run(rag_query)
        log_performance(logger, "RAG-запрос", time.time() - rag_start,
                       query=rag_query, response_length=len(response))
        logger.info(f"Ответ агента: {response[:200]}..." if len(response) > 200 else f"Ответ агента: {response}")
        
        # Тест 5: Запрос к внешнему API Tool
        logger.info("-" * 60)
        logger.info("TEST 5: Запрос к внешнему API Tool")
        api_start = time.time()
        api_query = "Расскажи интересный факт о кошках"
        response = agent.run(api_query)
        log_performance(logger, "API-запрос", time.time() - api_start,
                       query=api_query, response_length=len(response))
        logger.info(f"Ответ агента: {response}")
        
        # Итоги
        total_time = time.time() - start_time
        log_performance(logger, "ВСЕ ТЕСТЫ", total_time)
        logger.info("="*60)
        logger.info("ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        logger.info("="*60)
        
    except Exception as e:
        log_error(logger, "Тестирование", e)
        raise


if __name__ == "__main__":
    main()

