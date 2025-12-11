# 🚀 Руководство по выполнению ДЗ: RAG-агент с Pinecone и внешними API

## 📋 Введение

Это задание посвящено созданию **RAG-агента** (Retrieval-Augmented Generation), который:
- Хранит знания в векторной базе **Pinecone**
- Умеет читать URL-страницы, парсить их и добавлять в память
- Имеет инструмент (Tool) для запроса внешнего API
- Интегрируется с Telegram-ботом

**Важно:** Лектор столкнулся с множеством проблем из-за устаревших библиотек. Мы учли все эти проблемы и подготовили актуальные инструкции.

---

## 🛠 Предварительная настройка

### 1. Настройка Pinecone

1. Зайдите в [Pinecone Console](https://app.pinecone.io/)
2. Перейдите в **Database** → **Indexes** → **Create a new index**
3. Настройте индекс:
   - **Name**: `nemo` (или любое другое имя, но запомните его)
   - **Dimensions**: `1536` ⚠️ **ВАЖНО!** Это для модели `text-embedding-3-small`
   - **Metric**: `cosine`
4. Нажмите **Create Index**
5. Скопируйте **API Key** из настроек проекта

### 2. Подготовка API-ключей

Вам понадобятся следующие ключи:

```
OPENAI_API_KEY=sk-...           # Или ключ от ProxyAPI
PINECONE_API_KEY=pcsk_...       # Из Pinecone Console
TELEGRAM_BOT_TOKEN=7234...      # От @BotFather (опционально для бота)
```

---

## ⚡️ Выполнение с помощью Cursor

### Шаг 1: Создание проекта

1. Создайте папку для проекта, например `rag-memory-agent`
2. Откройте эту папку в **Cursor IDE**

### Шаг 2: Настройка правил Cursor

⚠️ **КРИТИЧЕСКИ ВАЖНО!**

Файл `.cursorrules` должен лежать в **корне** проекта. Он содержит правила, которые предотвращают использование устаревших импортов.

**Что делать:**
1. Скопируйте файл `.cursorrules` из архива в корень проекта
2. Cursor автоматически прочитает эти правила

### Шаг 3: Генерация кода (Vibe Coding 🎵)

Теперь самое интересное - **Cursor напишет весь код за вас!**

1. Откройте файл `genai-readme.md` из архива
2. Скопируйте **ВЕСЬ** текст из этого файла
3. В Cursor нажмите `Ctrl+L` (Windows/Linux) или `Cmd+L` (Mac) - откроется чат
4. Вставьте скопированный текст и нажмите **Enter**

Cursor начнет создавать файлы:
- ✅ `requirements.txt` (с правильными версиями!)
- ✅ `.env.example` (шаблон для ключей)
- ✅ `rag_agent.py` (логика RAG-агента)
- ✅ `main.py` (тестовый запуск)
- ✅ `telegram_bot.py` (интерфейс бота, опционально)

### Шаг 4: Установка зависимостей

⚠️ **ВАЖНО:** Проблемы с виртуальным окружением в Cursor

**Windows:**
```bash
# Создание виртуального окружения
python -m venv venv

# Активация (если Cursor не активировал автоматически)
.\venv\Scripts\Activate.ps1

# Установка зависимостей
pip install -r requirements.txt
```

**Mac/Linux:**
```bash
# Создание виртуального окружения
python3 -m venv venv

# Активация
source venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt
```

**Если Cursor не видит виртуальное окружение:**
- Перезапустите Cursor
- Или активируйте venv вручную в терминале перед установкой

### Шаг 5: Настройка переменных окружения

1. Скопируйте `.env.example` в `.env`
2. Заполните ваши реальные ключи:

```env
# .env файл
OPENAI_API_KEY=sk-ваш_ключ_здесь
OPENAI_BASE_URL=https://api.openai.com/v1  # Или ProxyAPI URL
PINECONE_API_KEY=pcsk_ваш_ключ_здесь
PINECONE_INDEX_NAME=nemo
EMBEDDING_MODEL=text-embedding-3-small
CHAT_MODEL=gpt-4o-mini

# Для Telegram бота (опционально)
TELEGRAM_BOT_TOKEN=7234...
```

### Шаг 6: Тестовый запуск

Проверим, что все работает:

```bash
python main.py
```

**Ожидаемый результат:**
```
✅ RAG-агент успешно инициализирован
🔍 Тестовый запрос в базу данных...
📦 Результаты: [] (база пока пустая, это нормально)
```

Если видите ошибки импорта - проверьте `.cursorrules` и `requirements.txt`.

---

## 🧪 Проверка функциональности (Сценарий сдачи)

### Вариант 1: Telegram бот (рекомендуется)

Если вы создали Telegram бота:

```bash
python telegram_bot.py
```

Откройте бота в Telegram и проверьте:

1. **Команда `/start`**
   - Бот должен ответить приветствием и списком команд

2. **Добавление URL в память**
   ```
   /add_url https://ru.wikipedia.org/wiki/Земля
   ```
   - Бот должен подтвердить обработку
   - В терминале увидите процесс создания эмбеддингов

3. **Поиск по базе**
   ```
   /search Что такое Земля?
   ```
   - Бот должен найти информацию в сохраненных данных

4. **Запрос к внешнему API**
   ```
   Расскажи интересный факт о кошках
   ```
   - Бот должен использовать Tool для запроса к Cat Facts API

### Вариант 2: Без бота (минимальный)

Если не создавали бота, добавьте в `main.py` тестовые функции:

```python
# Тест 1: Добавление URL
agent.process_url("https://ru.wikipedia.org/wiki/Python")

# Тест 2: Поиск
results = agent.search("Что такое Python?")
print(results)

# Тест 3: API запрос
fact = agent.get_cat_fact()
print(fact)
```

---

## 📸 Что должно быть на скриншотах для сдачи

1. **Структура проекта** (дерево файлов)
2. **Успешный запуск** `main.py` без ошибок
3. **Pinecone Console** - индекс с векторами (после добавления URL)
4. **Работа функций** (логи в терминале или ответы бота)

---

## 🐛 Типичные ошибки и решения

### ❌ Ошибка: `ImportError: cannot import name 'PineconeVectorStore'`

**Причина:** Устаревший импорт или неправильная версия пакета

**Решение:**
1. Проверьте, что в `requirements.txt` есть `langchain-pinecone`
2. Убедитесь, что в коде используется:
   ```python
   from langchain_pinecone import PineconeVectorStore
   ```
   А НЕ:
   ```python
   from langchain.vectorstores import Pinecone  # ❌ УСТАРЕВШЕЕ!
   ```

### ❌ Ошибка: Конфликт версий `pinecone`

**Причина:** Установлен `pinecone-client` вместо `pinecone`

**Решение:**
```bash
pip uninstall pinecone-client
pip install pinecone
```

### ❌ Ошибка: Пустые результаты поиска

**Причина:** Индекс пустой, или неправильное имя индекса

**Решение:**
1. Проверьте имя индекса в `.env` (должно совпадать с Pinecone Console)
2. Добавьте хотя бы один URL через `/add_url`

### ❌ Ошибка: Виртуальное окружение не активируется

**Причина:** Баг в Cursor (он не всегда видит venv)

**Решение:**
- Активируйте вручную перед запуском:
  ```bash
  # Windows
  .\venv\Scripts\Activate.ps1
  
  # Mac/Linux
  source venv/bin/activate
  ```

---

## 📦 Подготовка к сдаче на GitHub

### 1. Создание `.gitignore`

Обязательно создайте файл `.gitignore`:

```gitignore
# Виртуальное окружение
venv/
env/

# Секретные ключи
.env

# Python кэш
__pycache__/
*.py[cod]
*$py.class

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db
```

### 2. Подготовка README для репозитория

```markdown
# RAG Memory Agent with Pinecone

AI Agent with RAG capabilities: integrates Pinecone vector memory for long-term context, processes external URLs into embeddings, and utilizes external APIs (Tools).

## Features
- 🧠 Vector memory with Pinecone
- 🌐 URL content indexing
- 🤖 External API integration
- 💬 Telegram bot interface (optional)

## Tech Stack
- LangChain
- Pinecone
- OpenAI (embeddings & chat)
- Python 3.9+

## Quick Start
See `human-readme.md` for detailed instructions.
```

### 3. Загрузка на GitHub

```bash
git init
git add .
git commit -m "Initial commit: RAG agent with Pinecone integration"
git branch -M main
git remote add origin https://github.com/username/rag-memory-agent-python.git
git push -u origin main
```

---

## ✅ Чеклист перед сдачей

- [ ] Все файлы созданы и работают
- [ ] `main.py` запускается без ошибок
- [ ] `.env` настроен (но НЕ добавлен в Git!)
- [ ] `.gitignore` создан
- [ ] Pinecone индекс существует и имеет векторы
- [ ] README.md с описанием проекта
- [ ] Код загружен на GitHub
- [ ] Ссылка на репозиторий работает

---

## 🎯 Итоговый результат

После выполнения у вас будет:

1. ✅ **Работающий RAG-агент** с памятью в Pinecone
2. ✅ **Функция обработки URL** (парсинг → эмбеддинги → сохранение)
3. ✅ **API Tool** для внешних запросов
4. ✅ **Профессиональный GitHub репозиторий** для портфолио

**Время выполнения:** ~40 минут (как указано в уроке)

---

## 📚 Полезные ссылки

- [LangChain Documentation](https://python.langchain.com/docs/)
- [Pinecone Console](https://app.pinecone.io/)
- [OpenAI API Reference](https://platform.openai.com/docs/)

**Удачи с выполнением! 🚀**
