# 📝 Система логирования

Проект использует систему логирования для отслеживания работы RAG-агента, тестовых скриптов и Telegram бота.

## 📂 Структура логов

Логи сохраняются в директории `logs/` с именами файлов:
- `main_test_YYYYMMDD.log` - логи из `main.py`
- `test_agent_YYYYMMDD.log` - логи из `test_agent.py`
- `telegram_bot_YYYYMMDD.log` - логи из `telegram_bot.py`
- `rag_agent_YYYYMMDD.log` - логи из `rag_agent.py`

## 📊 Что логируется

### Основные операции:
- Инициализация агента
- Подключение к Pinecone
- Обработка URL (загрузка, чанкинг, сохранение)
- Поиск в базе знаний
- RAG-запросы к агенту
- Запросы к внешним API

### Метрики производительности:
- Время выполнения операций
- Количество обработанных чанков
- Количество найденных документов
- Длина ответов

### Ошибки:
- Полные traceback'и ошибок
- Контекст ошибок (URL, запросы, параметры)

### Telegram бот:
- ID и username пользователей
- Все команды и запросы
- Время обработки запросов

## 🔍 Формат логов

```
2024-12-11 16:30:45 - rag_agent - INFO - Инициализация RAG-агента...
2024-12-11 16:30:46 - rag_agent - INFO - Подключение к Pinecone установлено, индекс: nemo
2024-12-11 16:30:47 - rag_agent - PERFORMANCE - Инициализация RAG-агента | duration=2.15s
2024-12-11 16:30:50 - rag_agent - INFO - Обработка URL | url=https://example.com
2024-12-11 16:30:52 - rag_agent - PERFORMANCE - Обработка URL | duration=2.30s, url=https://example.com, chunks=160
```

## 📈 Анализ логов

### Поиск по логам:

```bash
# Найти все ошибки
grep "ERROR" logs/*.log

# Найти операции с URL
grep "Обработка URL" logs/*.log

# Найти медленные операции (>5 секунд)
grep "PERFORMANCE" logs/*.log | grep -E "duration=[5-9]\.|duration=[0-9]{2,}\."

# Найти запросы от конкретного пользователя Telegram
grep "user_id=123456789" logs/telegram_bot_*.log
```

### Статистика:

```bash
# Количество обработанных URL за день
grep "URL обработан" logs/rag_agent_*.log | wc -l

# Среднее время обработки URL
grep "Обработка URL.*PERFORMANCE" logs/rag_agent_*.log | \
  grep -oP "duration=\K[0-9.]+" | \
  awk '{sum+=$1; count++} END {print "Среднее время:", sum/count, "секунд"}'
```

## 🛠 Настройка

Уровень логирования настраивается в `logger_config.py`:
- `file_handler.setLevel(logging.DEBUG)` - все логи в файл
- `console_handler.setLevel(logging.INFO)` - только INFO и выше в консоль

Для изменения уровня логирования отредактируйте `logger_config.py`.

## 📝 Примеры использования

### Просмотр последних логов:
```bash
tail -f logs/rag_agent_$(date +%Y%m%d).log
```

### Поиск ошибок за сегодня:
```bash
grep "ERROR" logs/*_$(date +%Y%m%d).log
```

### Анализ производительности:
```bash
grep "PERFORMANCE" logs/rag_agent_$(date +%Y%m%d).log | \
  awk -F'|' '{print $2}' | \
  grep -oP "duration=\K[0-9.]+" | \
  sort -n
```

## ⚠️ Важно

- Логи не коммитятся в Git (добавлены в `.gitignore`)
- Логи ротируются по дням (новый файл каждый день)
- Старые логи можно удалять вручную для экономии места

