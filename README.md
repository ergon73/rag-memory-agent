# RAG Memory Agent with Pinecone

AI Agent with RAG (Retrieval-Augmented Generation) capabilities that integrates Pinecone vector memory for long-term context, processes external URLs into embeddings, and utilizes external APIs.

## 🚀 Features

- 🧠 **Vector Memory**: Persistent knowledge storage in Pinecone
- 🌐 **URL Processing**: Automatic web page parsing, chunking, and indexing
- 🔧 **API Tools**: Extensible tool system for external integrations (Cat Facts API example)
- 🤖 **LangChain Agent**: Smart routing and decision-making with tool calling
- 💬 **Telegram Bot**: User-friendly interface for interaction
- 📊 **Logging**: Comprehensive logging system for monitoring and analysis

## 🛠 Tech Stack

- **LangChain 1.1+** - Modern agent framework
- **Pinecone** - Vector database for embeddings
- **OpenAI** - Embeddings (`text-embedding-3-small`) & Chat models (`gpt-4o-mini`)
- **Python 3.9+**

## 📦 Installation

1. Clone the repository
   ```bash
   git clone <repository-url>
   cd rag-memory-agent
   ```

2. Create virtual environment
   ```bash
   python -m venv venv
   # Windows
   .\venv\Scripts\Activate.ps1
   # Mac/Linux
   source venv/bin/activate
   ```

3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

5. Run tests
   ```bash
   python main.py
   ```

## 📝 Usage

### Basic Usage

```python
from rag_agent import RAGAgent

# Initialize agent
agent = RAGAgent()

# Add URL to knowledge base
agent.process_url('https://ru.wikipedia.org/wiki/Python')

# Ask questions
response = agent.run("Что такое Python?")
print(response)
```

### Telegram Bot

```bash
python telegram_bot.py
```

**Commands:**
- `/start` - Show help message
- `/add_url <url>` - Add webpage to knowledge base
- `/search <query>` - Search in knowledge base
- Or just send a question!

### Testing

```bash
# Automatic tests
python test_agent.py --auto

# Interactive tests
python test_agent.py
```

## 🏗 Project Structure

```
rag-memory-agent/
├── rag_agent.py          # Main RAG agent class
├── main.py               # Basic testing script
├── test_agent.py         # Comprehensive test suite
├── telegram_bot.py       # Telegram bot interface
├── logger_config.py      # Logging configuration
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore           # Git ignore rules
├── README.md            # This file
├── REPORT.md            # Test report
├── LOGGING.md           # Logging documentation
└── logs/                # Log files (auto-generated)
```

## 📊 Test Results

All tests passed successfully! See `REPORT.md` for detailed test results.

**Summary:**
- ✅ 20+ tests passed
- ✅ RAG functionality verified
- ✅ All components working correctly
- ✅ 100% success rate

## 🔧 Configuration

### Required Environment Variables

```env
OPENAI_API_KEY=sk-...
PINECONE_API_KEY=pcsk-...
PINECONE_INDEX_NAME=nemo
```

### Optional Environment Variables

```env
OPENAI_BASE_URL=https://api.openai.com/v1
EMBEDDING_MODEL=text-embedding-3-small
CHAT_MODEL=gpt-4o-mini
TELEGRAM_BOT_TOKEN=...
PINECONE_ENVIRONMENT=aws:us-east-1
PINECONE_EMBEDDING_DIM=1536
PINECONE_METRIC=cosine
```

## 📚 Documentation

- `REPORT.md` - Comprehensive test report
- `LOGGING.md` - Logging system documentation
- `GITHUB_INFO.md` - GitHub repository information

## 🐛 Troubleshooting

Common issues and solutions:

- **Import errors**: Check that all dependencies are installed (`pip install -r requirements.txt`)
- **Pinecone connection errors**: Verify API key and index name in `.env`
- **Empty search results**: Add URLs to knowledge base using `agent.process_url()` or `/add_url` command
- **Encoding errors in Windows**: Logs use UTF-8 encoding, console may show garbled text but functionality works

## 📄 License

MIT

## 👨‍💻 Author

**Георгий Белянин (Georgy Belyanin)**  
📧 georgy.belyanin@gmail.com

Created as part of Vibe Coding course

## 🙏 Acknowledgments

- LangChain team for the excellent framework
- Pinecone for vector database infrastructure
- OpenAI for embeddings and chat models

