# 🤖 Инструкция для Cursor AI Agent

Ты — опытный Python разработчик, специализирующийся на LangChain, RAG-системах и векторных базах данных. Твоя задача — создать **полностью рабочий проект RAG-агента**, избегая типичных ошибок устаревших библиотек.

---

## 🎯 Цель задачи

Создать RAG-агента, который:

1. **Подключается к Pinecone** — векторная база для долговременной памяти
2. **Обрабатывает URL** — парсит веб-страницы, делит на чанки, векторизует и сохраняет
3. **Имеет API Tools** — декоратор `@tool` для запросов к внешним API
4. **Опционально: Telegram бот** — удобный интерфейс для взаимодействия

---

## 📂 Структура файлов, которую нужно создать

```
rag-memory-agent/
├── .env.example          # Шаблон переменных окружения
├── .gitignore            # Игнорируем секреты и кэш
├── requirements.txt      # Зависимости (ВАЖНО: правильные версии!)
├── rag_agent.py          # Класс RAG-агента + Tools
├── main.py               # Тестовый запуск и проверка
├── telegram_bot.py       # (Опционально) Интерфейс бота
└── README.md             # Краткое описание проекта
```

---

## 🛠 Технические требования (СТРОГО СОБЛЮДАТЬ!)

### 1. Файл `requirements.txt`

⚠️ **КРИТИЧЕСКИ ВАЖНО:** Используй только эти пакеты с правильными именами!

```txt
langchain
langchain-openai
langchain-pinecone
langchain-community
langchain-text-splitters
pinecone
beautifulsoup4
requests
python-dotenv
python-telegram-bot
```

**НЕ ИСПОЛЬЗУЙ:**
- ❌ `pinecone-client` (устаревший, вызывает конфликты)
- ❌ `langchain-core` (уже включен в langchain)

### 2. Файл `.env.example`

Создай шаблон с комментариями:

```env
# OpenAI API (или ProxyAPI)
OPENAI_API_KEY=sk-your-key-here
OPENAI_BASE_URL=https://api.openai.com/v1

# Pinecone
PINECONE_API_KEY=pcsk-your-key-here
PINECONE_INDEX_NAME=nemo

# Модели
EMBEDDING_MODEL=text-embedding-3-small
CHAT_MODEL=gpt-4o-mini

# Telegram (опционально)
TELEGRAM_BOT_TOKEN=your-bot-token-here
```

### 3. Файл `rag_agent.py` (ГЛАВНЫЙ!)

**Важные правила импорта:**

```python
# ✅ ПРАВИЛЬНЫЕ импорты (современный LangChain)
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_pinecone import PineconeVectorStore
from langchain_community.document_loaders import WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from pinecone import Pinecone
import os
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup
```

**❌ НЕ ИСПОЛЬЗУЙ (устаревшее):**
```python
from langchain.vectorstores import Pinecone  # ❌ УСТАРЕЛО!
from langchain.embeddings import OpenAIEmbeddings  # ❌ УСТАРЕЛО!
```

---

## 📝 Детальное ТЗ на реализацию

### Класс `RAGAgent`

```python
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
        load_dotenv()
        
        # Проверка обязательных переменных
        required_vars = ['OPENAI_API_KEY', 'PINECONE_API_KEY', 'PINECONE_INDEX_NAME']
        for var in required_vars:
            if not os.getenv(var):
                raise ValueError(f"Переменная окружения {var} не установлена!")
        
        # Инициализация компонентов
        self._init_pinecone()
        self._init_embeddings()
        self._init_vectorstore()
        self._init_agent()
```

### Метод 1: Инициализация Pinecone

```python
def _init_pinecone(self):
    """Инициализация Pinecone клиента"""
    pc = Pinecone(api_key=os.getenv('PINECONE_API_KEY'))
    self.index_name = os.getenv('PINECONE_INDEX_NAME')
    self.index = pc.Index(self.index_name)
```

### Метод 2: Инициализация эмбеддингов

```python
def _init_embeddings(self):
    """Инициализация OpenAI эмбеддингов"""
    self.embeddings = OpenAIEmbeddings(
        model=os.getenv('EMBEDDING_MODEL', 'text-embedding-3-small'),
        openai_api_key=os.getenv('OPENAI_API_KEY'),
        openai_api_base=os.getenv('OPENAI_BASE_URL')  # Для ProxyAPI
    )
```

### Метод 3: Создание векторного хранилища

```python
def _init_vectorstore(self):
    """Создание подключения к Pinecone векторному хранилищу"""
    self.vectorstore = PineconeVectorStore(
        index=self.index,
        embedding=self.embeddings,
        text_key="text"
    )
```

### Метод 4: Создание Tools (инструментов)

#### Tool 1: Поиск в векторной базе

```python
@tool
def search_knowledge_base(query: str) -> str:
    """
    Ищет релевантную информацию в базе знаний Pinecone.
    
    Args:
        query: Поисковый запрос
    
    Returns:
        Найденная информация из базы знаний
    """
    results = self.vectorstore.similarity_search(query, k=3)
    if not results:
        return "Информация не найдена в базе знаний."
    
    context = "\n\n".join([doc.page_content for doc in results])
    return f"Найденная информация:\n{context}"
```

#### Tool 2: Обработка URL

```python
def process_url(self, url: str) -> str:
    """
    Обрабатывает URL: парсит, делит на чанки, векторизует и сохраняет в Pinecone.
    
    Шаги:
    1. Загрузка контента с помощью WebBaseLoader или requests
    2. Парсинг HTML с BeautifulSoup
    3. Разбиение текста на чанки (RecursiveCharacterTextSplitter)
    4. Создание эмбеддингов
    5. Сохранение в Pinecone
    
    Args:
        url: Ссылка на веб-страницу
    
    Returns:
        Сообщение о результате обработки
    """
    try:
        # Загрузка страницы
        loader = WebBaseLoader(url)
        documents = loader.load()
        
        # Разбиение на чанки
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = text_splitter.split_documents(documents)
        
        # Сохранение в векторную базу
        self.vectorstore.add_documents(chunks)
        
        return f"✅ URL обработан: {len(chunks)} чанков добавлено в базу знаний"
        
    except Exception as e:
        return f"❌ Ошибка при обработке URL: {str(e)}"
```

#### Tool 3: Запрос к внешнему API (Cat Facts)

```python
@tool
def get_cat_fact() -> str:
    """
    Получает случайный факт о кошках из открытого API.
    
    Returns:
        Интересный факт о кошках
    """
    try:
        response = requests.get("https://catfact.ninja/fact", timeout=5)
        response.raise_for_status()
        data = response.json()
        return f"🐱 Факт о кошках: {data['fact']}"
    except Exception as e:
        return f"❌ Не удалось получить факт: {str(e)}"
```

### Метод 5: Создание агента

```python
def _init_agent(self):
    """Создание агента с инструментами"""
    # Создание LLM
    llm = ChatOpenAI(
        model=os.getenv('CHAT_MODEL', 'gpt-4o-mini'),
        openai_api_key=os.getenv('OPENAI_API_KEY'),
        openai_api_base=os.getenv('OPENAI_BASE_URL'),
        temperature=0.7
    )
    
    # Список инструментов
    tools = [
        self.search_knowledge_base,
        self.get_cat_fact
    ]
    
    # Промпт для агента
    prompt = ChatPromptTemplate.from_messages([
        ("system", """Ты — умный ассистент с доступом к базе знаний и внешним API.
        
Используй инструменты для ответа на вопросы:
- search_knowledge_base: для поиска информации в сохраненных данных
- get_cat_fact: для получения фактов о кошках

Всегда проверяй базу знаний перед ответом."""),
        MessagesPlaceholder(variable_name="chat_history", optional=True),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad")
    ])
    
    # Создание агента
    agent = create_tool_calling_agent(llm, tools, prompt)
    self.agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
```

### Метод 6: Запуск агента

```python
def run(self, query: str) -> str:
    """
    Выполняет запрос к агенту.
    
    Args:
        query: Вопрос пользователя
    
    Returns:
        Ответ агента
    """
    result = self.agent_executor.invoke({"input": query})
    return result['output']
```

---

## 4. Файл `main.py` (Тестирование)

Создай файл для проверки работоспособности:

```python
#!/usr/bin/env python3
"""
Тестовый скрипт для проверки RAG-агента
"""

from rag_agent import RAGAgent


def main():
    """Основная функция для тестирования"""
    print("🚀 Инициализация RAG-агента...")
    
    try:
        # Создание агента
        agent = RAGAgent()
        print("✅ RAG-агент успешно инициализирован\n")
        
        # Тест 1: Проверка подключения к Pinecone
        print("🔍 Тест 1: Проверка подключения к Pinecone")
        test_results = agent.vectorstore.similarity_search("test", k=1)
        print(f"📦 Результат: {len(test_results)} документов найдено")
        print("✅ Подключение к Pinecone работает\n")
        
        # Тест 2: Добавление URL (опционально)
        print("🔍 Тест 2: Обработка тестового URL")
        print("Для полного теста, раскомментируй строку ниже:")
        print("# result = agent.process_url('https://ru.wikipedia.org/wiki/Python')")
        print("# print(result)")
        print()
        
        # Тест 3: Запрос к агенту
        print("🔍 Тест 3: Запрос к API Tool")
        response = agent.run("Расскажи интересный факт о кошках")
        print(f"💬 Ответ агента: {response}\n")
        
        print("✅ Все тесты пройдены успешно!")
        
    except Exception as e:
        print(f"❌ Ошибка: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
```

---

## 5. Файл `telegram_bot.py` (ОПЦИОНАЛЬНО)

Если хочешь создать Telegram интерфейс:

```python
#!/usr/bin/env python3
"""
Telegram бот для RAG-агента
"""

import os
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

# Глобальный агент
load_dotenv()
agent = RAGAgent()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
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
    if not context.args:
        await update.message.reply_text("❌ Укажи URL: /add_url https://example.com")
        return
    
    url = context.args[0]
    await update.message.reply_text(f"⏳ Обрабатываю URL: {url}")
    
    result = agent.process_url(url)
    await update.message.reply_text(result)


async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /search"""
    if not context.args:
        await update.message.reply_text("❌ Укажи запрос: /search Что такое Python?")
        return
    
    query = " ".join(context.args)
    await update.message.reply_text(f"🔍 Ищу: {query}")
    
    response = agent.run(query)
    await update.message.reply_text(response)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик обычных сообщений"""
    user_message = update.message.text
    
    # Проверка на URL в сообщении
    if user_message.startswith("http"):
        await add_url(update, context)
        return
    
    # Обычный запрос к агенту
    await update.message.reply_text("💭 Думаю...")
    response = agent.run(user_message)
    await update.message.reply_text(response)


def main():
    """Запуск бота"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not token:
        print("❌ TELEGRAM_BOT_TOKEN не найден в .env")
        return
    
    app = Application.builder().token(token).build()
    
    # Регистрация обработчиков
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add_url", add_url))
    app.add_handler(CommandHandler("search", search))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("🤖 Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()
```

---

## 6. Файл `.gitignore`

```gitignore
# Виртуальное окружение
venv/
env/
.venv/

# Секретные ключи
.env

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
```

---

## 7. Файл `README.md`

```markdown
# RAG Memory Agent with Pinecone

AI Agent with RAG capabilities that integrates Pinecone vector memory for long-term context, processes external URLs into embeddings, and utilizes external APIs.

## 🚀 Features

- 🧠 **Vector Memory**: Persistent knowledge storage in Pinecone
- 🌐 **URL Processing**: Automatic web page indexing
- 🔧 **API Tools**: Extensible tool system for external integrations
- 🤖 **LangChain Agent**: Smart routing and decision-making
- 💬 **Telegram Bot** (optional): Easy-to-use interface

## 🛠 Tech Stack

- **LangChain** - Agent framework
- **Pinecone** - Vector database
- **OpenAI** - Embeddings & Chat models
- **Python 3.9+**

## 📦 Installation

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill in your API keys
4. Run: `python main.py`

## 📝 Usage

See `human-readme.md` for detailed instructions.

## 🏗 Project Structure

- `rag_agent.py` - Main RAG agent class
- `main.py` - Testing and validation
- `telegram_bot.py` - Telegram interface (optional)

## 📄 License

MIT

## 👨‍💻 Author

Created as part of Vibe Coding course
```

---

## 🚀 Твои действия (Cursor AI)

1. **Проанализируй** этот промпт полностью
2. **Создай** все перечисленные файлы
3. **Используй** правильные импорты (из `.cursorrules`)
4. **Добавь** комментарии на русском языке
5. **Убедись**, что код готов к запуску (production-ready)

**Важно:** 
- Все импорты должны быть из современных пакетов (`langchain_pinecone`, `langchain_openai`)
- Декоратор `@tool` должен быть из `langchain_core.tools`
- Метод `similarity_search` используется для поиска в Pinecone
- Обработка ошибок (try-except) везде, где идет работа с внешними API

---

## ✅ Критерии успешности

После генерации кода:
- [ ] Файл `main.py` запускается без ошибок импорта
- [ ] Подключение к Pinecone успешное (видны логи)
- [ ] Функция `process_url` корректно обрабатывает ссылки
- [ ] API Tool (`get_cat_fact`) возвращает данные
- [ ] Код следует PEP 8 и имеет docstrings

**Готово! Начинай генерацию! 🎨**
