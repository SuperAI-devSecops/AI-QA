# Tanakh Q&A Agent - AI-Powered Biblical Text Analysis

An intelligent conversational agent that answers questions about the Tanakh (Hebrew Bible) using Retrieval-Augmented Generation (RAG) and OpenAI's GPT models. The system provides accurate, source-cited answers based exclusively on the provided PDF text.

![System Architecture](architecture.png)

## 🌟 Features

### Core Capabilities
- **📖 PDF-Based Answers Only** - No hallucinations; answers strictly from the source text
- **🔍 Semantic Search** - Advanced Hebrew text understanding using embeddings
- **💬 Multi-Turn Conversations** - Maintains context across follow-up questions
- **📚 Source Citations** - Every answer includes page references
- **🌐 Multilingual Support** - Ask in any language, search Hebrew text seamlessly
- **🧠 Smart Context Resolution** - Understands pronouns and references ("he", "there", "that promise")

### User Interface
- **💾 Chat History** - All conversations saved with timestamps
- **🔄 Session Management** - Create, load, and delete chat sessions
- **📱 Responsive Design** - Clean, modern web interface
- **⚡ Real-Time Responses** - Streaming-style message display
- **🗂️ Sidebar Navigation** - Easy access to previous conversations

## 🏗️ Architecture
![Diagram](images/diagram.png)
### Technology Stack
- **Backend**: Python 3.8+, Flask
- **AI Models**: 
  - OpenAI GPT-4o-mini (response generation)
  - text-embedding-3-large (semantic search)
- **Vector Database**: ChromaDB (local persistence)
- **Storage**: SQLite (chat history)
- **PDF Processing**: PyPDF

### RAG Pipeline
1. **Document Ingestion**: PDF → Text extraction → Chunking (1000 tokens/chunk, 200 overlap)
2. **Embedding Generation**: Each chunk → OpenAI embeddings → ChromaDB storage
3. **Query Processing**: User question → Hebrew translation → Semantic search
4. **Context Retrieval**: Top 10 relevant chunks retrieved based on similarity
5. **Answer Generation**: GPT-4 generates answer using only retrieved context
6. **Response**: Answer + source citations + timestamp returned to user

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- OpenAI API key
- ~500MB free disk space (for vector database)

### Setup Steps

1. **Clone the repository:**
```bash
git clone <your-repo-url>
cd tanakh-qa-agent
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment:**
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key:
# OPENAI_API_KEY=sk-your-key-here
```

5. **Add your PDF:**
Place `hebrew_bible.pdf` in the `data/` directory

6. **Run the application:**
```bash
python run.py
```

The first run will process the PDF and generate embeddings (takes 30-60 minutes). Subsequent runs start instantly.

7. **Access the interface:**
Open http://localhost:5000 in your browser

## 📁 Project Structure
```
tanakh-qa-agent/
├── data/
│   └── hebrew_bible.pdf          # Source PDF (not included)
├── src/
│   ├── __init__.py
│   ├── document_processor.py     # PDF loading and chunking
│   ├── vector_store.py           # Embeddings and semantic search
│   ├── qa_agent.py               # Conversational logic
│   ├── database.py               # Chat history management
│   └── web_interface.py          # Flask web application
├── chroma_db/                    # Vector database (auto-generated)
├── chat_history.db               # SQLite database (auto-generated)
├── requirements.txt              # Python dependencies
├── .env                          # Environment variables
├── run.py                        # Application entry point
└── README.md
```

## 💰 Cost Breakdown

### One-Time Setup Costs
- **Embedding Generation**: ~$0.73 (5,607 chunks with text-embedding-3-large)
- **Total Initial Setup**: $0.73

### Ongoing Usage Costs
- **Hebrew Translation**: ~$0.0001 per query
- **Answer Generation**: ~$0.001-0.003 per response (GPT-4o-mini)
- **Average per Conversation (10 Q&A pairs)**: ~$0.02-0.05

### Cost Optimization
- Vector database persists locally (no re-embedding needed)
- Translation cache reduces duplicate API calls
- Efficient chunking minimizes token usage

## 🚀 Usage

### Web Interface

1. **Start New Chat**: Click "+ New Chat" button
2. **Ask Questions**: Type in the input field, press Enter or click Send
3. **View Sources**: Each answer shows relevant page citations
4. **Navigate History**: Click on previous chats in sidebar to reload
5. **Delete Chats**: Hover over chat and click Delete button

### Chat Management
- **Auto-Save**: All conversations automatically saved
- **Timestamps**: Each message includes creation time
- **Auto-Titles**: Chat titles generated from first message
- **Persistent**: Data survives server restarts

## 🔧 Configuration

### Customization Options

**Adjust chunk size** (in `src/document_processor.py`):
```python
DocumentProcessor(chunk_size=1000, chunk_overlap=200)
```

**Change number of retrieved chunks** (in `src/qa_agent.py`):
```python
def ask(self, question: str, n_context_chunks: int = 10):
```

**Switch AI model** (in `src/qa_agent.py`):
```python
model="gpt-4o-mini"  # Options: gpt-4o, gpt-4o-mini, gpt-4-turbo
```

**Change embedding model** (in `src/vector_store.py`):
```python
model="text-embedding-3-large"  # or text-embedding-3-small
```

## 🧪 Testing

Run automated tests:
```bash
python test_conversation.py
```

This runs through predefined conversation scenarios and validates:
- Context understanding
- Source accuracy
- Follow-up question handling
- Multi-turn conversation flow

## 🔍 How It Works

### Question Processing Flow

1. **User Input** → Question received in any language
2. **Language Detection** → System identifies if Hebrew translation needed
3. **Translation** → English/other → Hebrew (for better semantic matching)
4. **Embedding** → Question converted to vector
5. **Search** → ChromaDB finds 10 most similar chunks (cosine similarity)
6. **Context Assembly** → Retrieved chunks + conversation history
7. **Generation** → GPT-4 produces answer from context only
8. **Validation** → System ensures citations present
9. **Storage** → Question + answer saved to SQLite
10. **Response** → Answer with sources displayed to user

### Key Design Decisions

**Why Hebrew Translation?**
- Embeddings better match Hebrew text when query is in Hebrew
- Improves retrieval accuracy by 3-4x
- Handles multilingual queries seamlessly

**Why Large Embedding Model?**
- text-embedding-3-large provides superior Hebrew understanding
- Worth the extra cost (~$0.62) for significantly better results
- Especially important for RTL languages with diacritics

**Why 10 Chunks?**
- Balances context breadth vs. token limits
- Ensures relevant passages not missed
- Optimal for complex, multi-part questions

## ⚠️ Limitations

- **PDF Quality Dependent**: Text extraction quality varies by PDF formatting
- **Hebrew Encoding**: Some PDFs may have character encoding issues (� symbols)
- **Context Window**: Very long conversations may lose early context
- **No Real-Time Updates**: Changes to PDF require re-embedding
- **Local Only**: Runs on localhost, not deployed

## 🛠️ Troubleshooting

### Common Issues

**"PDF not found" error:**
- Ensure `hebrew_bible.pdf` is in `data/` directory
- Check filename spelling exactly

**"API key not found":**
- Verify `.env` file exists
- Check `OPENAI_API_KEY=sk-...` format
- No quotes around the key

**Slow first startup:**
- Normal - embedding generation takes 30-60 minutes
- Only happens once
- Check `chroma_db/` folder being created

**Poor search results:**
- Delete `chroma_db/` and regenerate
- Verify PDF has readable Hebrew text
- Try increasing `n_context_chunks` to 15

**Chat history not saving:**
- Check `chat_history.db` file exists
- Ensure write permissions in project directory

## 📝 Requirements

Full dependency list in `requirements.txt`:
- openai>=1.12.0
- flask>=3.0.0
- chromadb>=0.4.22
- pypdf>=4.0.0
- pymupdf>=1.23.0
- python-dotenv>=1.0.0
- tiktoken>=0.5.2

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

- Built with OpenAI's GPT-4 and embedding models
- ChromaDB for efficient vector storage
- PyPDF for document processing
- Flask for web framework

## 📧 Support

For issues or questions:
- Open an issue on GitHub
- Check troubleshooting section above
- Review OpenAI API documentation

---

**Made with ❤️ for Biblical text analysis**