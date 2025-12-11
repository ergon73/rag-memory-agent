#!/usr/bin/env python3
"""
RAG-агент с долговременной памятью в Pinecone и возможностью обработки URL.
"""

import os
import time
from typing import List
from dotenv import load_dotenv
from logger_config import setup_logger, log_operation, log_error, log_performance

# Настройка логирования
logger = setup_logger("rag_agent")

# ✅ ПРАВИЛЬНЫЕ импорты (современный LangChain)
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_pinecone import PineconeVectorStore
from langchain_community.document_loaders import WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.agents import create_agent
from langchain_core.tools import tool
# from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder  # Не используется в новом API
from langchain_core.documents import Document

from pinecone import Pinecone
import requests


class RAGAgent:
    """
    RAG-агент с памятью в Pinecone и возможностью обработки URL.
    """
    
    def __init__(self):
        """
        Инициализация агента:
        1. Загрузка переменных окружения
        2. Инициализация Pinecone клиента
        3. Инициализация эмбеддингов (OpenAI)
        4. Создание векторного хранилища
        5. Создание агента с инструментами
        """
        start_time = time.time()
        logger.info("Инициализация RAG-агента...")
        load_dotenv()
        
        # Проверка обязательных переменных
        required_vars = ['OPENAI_API_KEY', 'PINECONE_API_KEY', 'PINECONE_INDEX_NAME']
        for var in required_vars:
            if not os.getenv(var):
                logger.error(f"Переменная окружения {var} не установлена!")
                raise ValueError(f"Переменная окружения {var} не установлена!")
        
        # Инициализация компонентов
        self._init_pinecone()
        self._init_embeddings()
        self._init_vectorstore()
        self._init_text_splitter()
        self._init_agent()
        
        duration = time.time() - start_time
        log_performance(logger, "Инициализация RAG-агента", duration)
        logger.info("RAG-агент успешно инициализирован")
    
    def _init_pinecone(self) -> None:
        """
        Инициализация Pinecone клиента.
        
        Примечание: В новом API Pinecone (2024+) параметр PINECONE_ENVIRONMENT 
        не требуется - регион определяется автоматически через API.
        
        PINECONE_EMBEDDING_DIM и PINECONE_METRIC - опциональные параметры,
        используются только для валидации или создания индекса программно.
        """
        logger.debug("Инициализация Pinecone клиента...")
        api_key = os.getenv('PINECONE_API_KEY')
        if not api_key:
            logger.error("PINECONE_API_KEY не установлен!")
            raise ValueError("PINECONE_API_KEY не установлен!")
        
        # Новый API Pinecone - environment определяется автоматически
        # Старый способ: pinecone.init(api_key=..., environment=...) - устарел
        pc = Pinecone(api_key=api_key)
        self.index_name = os.getenv('PINECONE_INDEX_NAME')
        
        if not self.index_name:
            logger.error("PINECONE_INDEX_NAME не установлен!")
            raise ValueError("PINECONE_INDEX_NAME не установлен!")
        
        # Проверка существования индекса
        logger.debug(f"Проверка существования индекса: {self.index_name}")
        if self.index_name not in pc.list_indexes().names():
            error_msg = (
                f"Индекс '{self.index_name}' не существует в Pinecone!\n"
                f"Создайте индекс в Pinecone Console:\n"
                f"  - Name: {self.index_name}\n"
                f"  - Dimensions: {os.getenv('PINECONE_EMBEDDING_DIM', '1536')} (для text-embedding-3-small)\n"
                f"  - Metric: {os.getenv('PINECONE_METRIC', 'cosine')}"
            )
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        self.index = pc.Index(self.index_name)
        logger.info(f"Подключение к Pinecone установлено, индекс: {self.index_name}")
    
    def _init_embeddings(self) -> None:
        """Инициализация OpenAI эмбеддингов"""
        self.embeddings = OpenAIEmbeddings(
            model=os.getenv('EMBEDDING_MODEL', 'text-embedding-3-small'),
            openai_api_key=os.getenv('OPENAI_API_KEY'),
            openai_api_base=os.getenv('OPENAI_BASE_URL')  # Для ProxyAPI
        )
    
    def _init_vectorstore(self) -> None:
        """Создание подключения к Pinecone векторному хранилищу"""
        self.vectorstore = PineconeVectorStore(
            index=self.index,
            embedding=self.embeddings,
            text_key="text"
        )
    
    def _init_text_splitter(self) -> None:
        """Инициализация text splitter для разбиения текста на чанки"""
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
    
    def _init_agent(self) -> None:
        """Создание агента с инструментами"""
        # Создание LLM
        llm = ChatOpenAI(
            model=os.getenv('CHAT_MODEL', 'gpt-4o-mini'),
            openai_api_key=os.getenv('OPENAI_API_KEY'),
            openai_api_base=os.getenv('OPENAI_BASE_URL'),
            temperature=0.7
        )
        
        # Создание инструментов
        # Привязываем self к функциям для доступа к vectorstore
        search_tool = self._create_search_tool()
        cat_fact_tool = get_cat_fact
        
        tools = [search_tool, cat_fact_tool]
        
        # Создание агента (новый API LangChain 1.1+)
        # create_agent возвращает скомпилированный граф
        self.agent_executor = create_agent(
            model=llm,
            tools=tools,
            system_prompt="""Ты — умный ассистент с доступом к базе знаний и внешним API.
        
Используй инструменты для ответа на вопросы:
- search_knowledge_base: для поиска информации в сохраненных данных
- get_cat_fact: для получения фактов о кошках

Всегда проверяй базу знаний перед ответом."""
        )
    
    def _create_search_tool(self):
        """Создает tool для поиска в базе знаний"""
        vectorstore = self.vectorstore  # Сохраняем ссылку для замыкания
        
        @tool
        def search_knowledge_base(query: str) -> str:
            """
            Ищет релевантную информацию в базе знаний Pinecone.
            
            Args:
                query: Поисковый запрос
            
            Returns:
                Найденная информация из базы знаний
            """
            try:
                logger.debug(f"Поиск в базе знаний: {query}")
                results = vectorstore.similarity_search(query, k=3)
                if not results:
                    logger.info(f"Поиск не дал результатов: {query}")
                    return "Информация не найдена в базе знаний."
                
                logger.info(f"Найдено документов: {len(results)}")
                context = "\n\n".join([doc.page_content for doc in results])
                return f"Найденная информация:\n{context}"
            except Exception as e:
                logger.error(f"Ошибка при поиске: {e}", exc_info=True)
                return f"Ошибка при поиске: {str(e)}"
        
        return search_knowledge_base
    
    def process_url(self, url: str) -> str:
        """
        Обрабатывает URL: парсит, делит на чанки, векторизует и сохраняет в Pinecone.
        
        Шаги:
        1. Загрузка контента с помощью WebBaseLoader
        2. Разбиение текста на чанки (RecursiveCharacterTextSplitter)
        3. Создание эмбеддингов и сохранение в Pinecone
        
        Args:
            url: Ссылка на веб-страницу
        
        Returns:
            Сообщение о результате обработки
        """
        start_time = time.time()
        log_operation(logger, "Обработка URL", url=url)
        
        try:
            # Загрузка страницы
            logger.debug(f"Загрузка контента с URL: {url}")
            loader = WebBaseLoader(url)
            documents = loader.load()
            
            if not documents:
                logger.warning(f"Не удалось загрузить контент с URL: {url}")
                return f"[ERROR] Не удалось загрузить контент с URL: {url}"
            
            logger.info(f"Загружено документов: {len(documents)}")
            
            # Разбиение на чанки
            logger.debug("Разбиение документов на чанки...")
            chunks = self.text_splitter.split_documents(documents)
            
            if not chunks:
                logger.warning("Не удалось разбить документ на чанки")
                return f"[ERROR] Не удалось разбить документ на чанки"
            
            logger.info(f"Создано чанков: {len(chunks)}")
            
            # Сохранение в векторную базу
            logger.debug("Сохранение чанков в Pinecone...")
            self.vectorstore.add_documents(chunks)
            
            duration = time.time() - start_time
            log_performance(logger, "Обработка URL", duration, url=url, chunks=len(chunks))
            
            result = f"[OK] URL обработан: {len(chunks)} чанков добавлено в базу знаний"
            logger.info(result)
            return result
            
        except Exception as e:
            log_error(logger, "Обработка URL", e, url=url)
            return f"[ERROR] Ошибка при обработке URL: {str(e)}"
    
    def run(self, query: str) -> str:
        """
        Выполняет запрос к агенту.
        
        Args:
            query: Вопрос пользователя
        
        Returns:
            Ответ агента
        """
        start_time = time.time()
        log_operation(logger, "RAG-запрос", query=query)
        
        try:
            # Новый API: граф принимает словарь с сообщениями
            logger.debug(f"Выполнение запроса к агенту: {query[:100]}...")
            result = self.agent_executor.invoke({"messages": [("human", query)]})
            
            # Результат может быть в разных форматах в зависимости от версии
            if isinstance(result, dict):
                # Проверяем разные возможные ключи для ответа
                if 'messages' in result:
                    # Берем последнее сообщение от ассистента
                    messages = result['messages']
                    if messages and hasattr(messages[-1], 'content'):
                        response = messages[-1].content
                    elif messages:
                        response = str(messages[-1])
                    else:
                        response = "Пустой ответ от агента"
                elif 'output' in result:
                    response = result['output']
                else:
                    response = str(result)
            else:
                response = str(result)
            
            duration = time.time() - start_time
            log_performance(logger, "RAG-запрос", duration, 
                          query=query, response_length=len(response))
            logger.info(f"Запрос обработан, длина ответа: {len(response)} символов")
            
            return response
        except Exception as e:
            log_error(logger, "RAG-запрос", e, query=query)
            return f"[ERROR] Ошибка при выполнении запроса: {str(e)}"


@tool
def get_cat_fact() -> str:
    """
    Получает случайный факт о кошках из открытого API.
    
    Returns:
        Интересный факт о кошках
    """
    try:
        logger.debug("Запрос к Cat Facts API...")
        response = requests.get("https://catfact.ninja/fact", timeout=5)
        response.raise_for_status()
        data = response.json()
        fact = data['fact']
        logger.info(f"Получен факт о кошках: {fact[:50]}...")
        return f"[CAT FACT] Факт о кошках: {fact}"
    except Exception as e:
        logger.error(f"Ошибка при запросе к Cat Facts API: {e}", exc_info=True)
        return f"[ERROR] Не удалось получить факт: {str(e)}"

