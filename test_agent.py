#!/usr/bin/env python3
"""
Интерактивный тестовый скрипт для проверки RAG-агента
"""

import time
from rag_agent import RAGAgent
import sys
from logger_config import setup_logger, log_operation, log_error, log_performance

# Настройка логирования
logger = setup_logger("test_agent")


def print_separator():
    """Печатает разделитель"""
    print("\n" + "="*60 + "\n")


def test_initialization():
    """Тест 1: Инициализация агента"""
    logger.info("[TEST 1] Инициализация RAG-агента")
    logger.info("-" * 60)
    try:
        agent = RAGAgent()
        logger.info("[OK] RAG-агент успешно инициализирован")
        logger.info(f"[INFO] Индекс Pinecone: {agent.index_name}")
        print("[OK] RAG-агент успешно инициализирован")
        print(f"[INFO] Индекс Pinecone: {agent.index_name}")
        return agent
    except Exception as e:
        log_error(logger, "Инициализация агента", e)
        print(f"[ERROR] Ошибка инициализации: {str(e)}")
        return None


def test_pinecone_connection(agent):
    """Тест 2: Подключение к Pinecone"""
    logger.info("\n[TEST 2] Проверка подключения к Pinecone")
    logger.info("-" * 60)
    try:
        start_time = time.time()
        results = agent.vectorstore.similarity_search("test", k=1)
        duration = time.time() - start_time
        log_performance(logger, "Подключение к Pinecone", duration, found_documents=len(results))
        logger.info(f"[OK] Подключение работает")
        logger.info(f"[INFO] Найдено документов: {len(results)}")
        print(f"[OK] Подключение работает")
        print(f"[INFO] Найдено документов: {len(results)}")
        return True
    except Exception as e:
        log_error(logger, "Подключение к Pinecone", e)
        print(f"[ERROR] Ошибка подключения: {str(e)}")
        return False


def test_add_url(agent):
    """Тест 3: Добавление URL в базу знаний"""
    print("\n[TEST 3] Добавление URL в базу знаний")
    print("-" * 60)
    
    # Проверяем, есть ли уже данные
    current_count = len(agent.vectorstore.similarity_search("Python", k=100))
    print(f"[INFO] Текущее количество документов в базе: {current_count}")
    
    url = input("\nВведите URL для добавления (или Enter для пропуска): ").strip()
    if not url:
        print("[SKIP] Пропущено")
        return True
    
    try:
        print(f"[INFO] Обработка URL: {url}")
        result = agent.process_url(url)
        print(f"[OK] {result}")
        return True
    except Exception as e:
        print(f"[ERROR] Ошибка: {str(e)}")
        return False


def test_search(agent):
    """Тест 4: Поиск в базе знаний"""
    print("\n[TEST 4] Поиск в базе знаний")
    print("-" * 60)
    
    query = input("Введите поисковый запрос (или Enter для тестового): ").strip()
    if not query:
        query = "Что такое Python?"
        print(f"[INFO] Используется тестовый запрос: {query}")
    
    try:
        results = agent.vectorstore.similarity_search(query, k=3)
        print(f"[OK] Найдено документов: {len(results)}")
        
        if results:
            print("\n[INFO] Первые результаты:")
            for i, doc in enumerate(results[:3], 1):
                print(f"\n--- Результат {i} ---")
                print(doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content)
        else:
            print("[WARNING] Документы не найдены. Добавьте URL через тест 3.")
        
        return True
    except Exception as e:
        print(f"[ERROR] Ошибка поиска: {str(e)}")
        return False


def test_rag_query(agent):
    """Тест 5: RAG-запрос к агенту"""
    print("\n[TEST 5] RAG-запрос к агенту (с использованием базы знаний)")
    print("-" * 60)
    
    query = input("Введите вопрос для агента (или Enter для тестового): ").strip()
    if not query:
        query = "Что такое Python? Расскажи кратко"
        print(f"[INFO] Используется тестовый запрос: {query}")
    
    try:
        print(f"\n[INFO] Обработка запроса...")
        response = agent.run(query)
        print(f"\n[OK] Ответ агента:")
        print("-" * 60)
        print(response)
        print("-" * 60)
        return True
    except Exception as e:
        print(f"[ERROR] Ошибка: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_external_api(agent):
    """Тест 6: Запрос к внешнему API"""
    logger.info("\n[TEST 6] Запрос к внешнему API (Cat Facts)")
    logger.info("-" * 60)
    
    try:
        logger.info("Запрос факта о кошках...")
        start_time = time.time()
        response = agent.run("Расскажи интересный факт о кошках")
        duration = time.time() - start_time
        log_performance(logger, "Запрос к внешнему API", duration, response_length=len(response))
        logger.info(f"[OK] Ответ получен: {response[:100]}...")
        print(f"\n[OK] Ответ:")
        print("-" * 60)
        print(response)
        print("-" * 60)
        return True
    except Exception as e:
        log_error(logger, "Запрос к внешнему API", e)
        print(f"[ERROR] Ошибка: {str(e)}")
        return False


def test_add_url_auto(agent, url: str = None):
    """Тест 3: Добавление URL в базу знаний (автоматический режим)"""
    logger.info("-" * 60)
    logger.info("TEST 3: Добавление URL в базу знаний (автоматический режим)")
    logger.info("-" * 60)
    
    # Проверяем, есть ли уже данные
    try:
        current_count = len(agent.vectorstore.similarity_search("Python", k=100))
        logger.info(f"Текущее количество документов в базе: {current_count}")
    except:
        current_count = 0
    
    # Если URL не указан, пропускаем тест
    if not url:
        logger.info("URL не указан, пропускаем тест добавления")
        return True
    
    try:
        logger.info(f"Обработка URL: {url}")
        start_time = time.time()
        result = agent.process_url(url)
        duration = time.time() - start_time
        log_performance(logger, "Обработка URL", duration, url=url)
        logger.info(f"Результат: {result}")
        return True
    except Exception as e:
        log_error(logger, "Обработка URL", e, url=url)
        return False


def test_search_auto(agent, query: str = "Что такое Python?"):
    """Тест 4: Поиск в базе знаний (автоматический режим)"""
    logger.info("-" * 60)
    logger.info(f"TEST 4: Поиск в базе знаний (запрос: {query})")
    logger.info("-" * 60)
    
    try:
        start_time = time.time()
        results = agent.vectorstore.similarity_search(query, k=3)
        duration = time.time() - start_time
        log_performance(logger, "Поиск в базе", duration, query=query, found_documents=len(results))
        logger.info(f"Найдено документов: {len(results)}")
        
        if results:
            logger.debug(f"Первый результат: {results[0].page_content[:200]}...")
        
        return True
    except Exception as e:
        log_error(logger, "Поиск в базе", e, query=query)
        return False


def test_rag_query_auto(agent, query: str = "Что такое Python? Расскажи кратко"):
    """Тест 5: RAG-запрос к агенту (автоматический режим)"""
    logger.info("-" * 60)
    logger.info(f"TEST 5: RAG-запрос к агенту (запрос: {query})")
    logger.info("-" * 60)
    
    try:
        logger.info("Обработка запроса...")
        start_time = time.time()
        response = agent.run(query)
        duration = time.time() - start_time
        log_performance(logger, "RAG-запрос", duration, query=query, response_length=len(response))
        logger.info(f"Ответ агента (первые 200 символов): {response[:200]}...")
        return True
    except Exception as e:
        log_error(logger, "RAG-запрос", e, query=query)
        return False


def run_all_tests():
    """Запуск всех тестов автоматически"""
    logger.info("="*60)
    logger.info("АВТОМАТИЧЕСКОЕ ТЕСТИРОВАНИЕ")
    logger.info("="*60)
    
    agent = test_initialization()
    if not agent:
        return False
    
    results = []
    results.append(("Инициализация", True))
    results.append(("Подключение к Pinecone", test_pinecone_connection(agent)))
    # Пропускаем добавление URL в автоматическом режиме (чтобы не дублировать данные)
    results.append(("Добавление URL", test_add_url_auto(agent, url=None)))
    results.append(("Поиск в базе", test_search_auto(agent)))
    results.append(("RAG-запрос", test_rag_query_auto(agent)))
    results.append(("Внешний API", test_external_api(agent)))
    
    print_separator()
    print("ИТОГИ ТЕСТИРОВАНИЯ:")
    print("-" * 60)
    for test_name, result in results:
        status = "[OK]" if result else "[FAIL]"
        print(f"{status} {test_name}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    print(f"\nПройдено: {passed}/{total}")
    
    return passed == total


def interactive_mode():
    """Интерактивный режим тестирования"""
    print("\n" + "="*60)
    print("ИНТЕРАКТИВНОЕ ТЕСТИРОВАНИЕ")
    print("="*60)
    
    agent = test_initialization()
    if not agent:
        return
    
    while True:
        print_separator()
        print("Выберите тест:")
        print("1. Проверка подключения к Pinecone")
        print("2. Добавление URL в базу знаний")
        print("3. Поиск в базе знаний")
        print("4. RAG-запрос к агенту")
        print("5. Запрос к внешнему API")
        print("6. Запустить все тесты автоматически")
        print("0. Выход")
        
        choice = input("\nВаш выбор: ").strip()
        
        if choice == "0":
            print("\n[INFO] Выход из тестирования")
            break
        elif choice == "1":
            test_pinecone_connection(agent)
        elif choice == "2":
            test_add_url(agent)
        elif choice == "3":
            test_search(agent)
        elif choice == "4":
            test_rag_query(agent)
        elif choice == "5":
            test_external_api(agent)
        elif choice == "6":
            run_all_tests()
            break
        else:
            print("[ERROR] Неверный выбор")


def main():
    """Главная функция"""
    if len(sys.argv) > 1 and sys.argv[1] == "--auto":
        # Автоматический режим
        success = run_all_tests()
        sys.exit(0 if success else 1)
    else:
        # Интерактивный режим
        interactive_mode()


if __name__ == "__main__":
    main()

