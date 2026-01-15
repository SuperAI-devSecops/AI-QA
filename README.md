# Tanakh Q&A Agent

A conversational AI agent that answers questions about the Tanakh (Hebrew Bible) based solely on the provided PDF text, using OpenAI's API.

## Features

- ✅ **PDF-based answers only** - No hallucination from general knowledge
- ✅ **Multi-turn conversations** - Maintains context across questions
- ✅ **Source citations** - Always provides page numbers
- ✅ **Semantic search** - Uses embeddings for accurate retrieval
- ✅ **Web interface** - Simple, intuitive chat UI

## Architecture

1. **Document Processing**: Loads PDF and splits into semantic chunks
2. **Vector Store**: Creates embeddings using OpenAI and stores in ChromaDB
3. **RAG Pipeline**: Retrieves relevant chunks for each question
4. **Conversational Agent**: Maintains context and generates answers using GPT-4

## Installation

### Prerequisites
- Python 3.8+
- OpenAI API key

### Setup

1. Clone the repository:
```bash
git clone <your-repo-url>
cd tanakh-qa-agent
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create `.env` file:
```bash
cp .env.example .env
```

5. Add your OpenAI API key to `.env`:
```
OPENAI_API_KEY=sk-...
```

6. Place `hebrew_bible.pdf` in the `data/` directory

## Usage

### Run Web Interface
```bash
python run.py
```

Then open http://localhost:5000 in your browser.

### Example Conversation Flow

See `example_conversation.md` for a complete example demonstrating:
- Initial questions
- Follow-up questions with context references
- Quote requests with source citations
- Comparative questions across conversation history

## Project Structure
```
tanakh-qa-agent/
├── src/
│   ├── document_processor.py   # PDF loading and chunking
│   ├── vector_store.py          # Embeddings and search
│   ├── qa_agent.py              # Conversational logic
│   └── web_interface.py         # Flask web UI
├── data/
│   └── hebrew_bible.pdf         # Source document
├── run.py                       # Main entry point
└── requirements.txt             # Dependencies
```

## How It Works

1. **Document Loading**: PDF is loaded and split into overlapping chunks (1000 tokens each)
2. **Embedding Generation**: Each chunk is embedded using `text-embedding-3-small`
3. **Vector Storage**: Embeddings stored in ChromaDB for fast similarity search
4. **Query Processing**: User question is embedded and similar chunks retrieved
5. **Answer Generation**: GPT-4 generates answer based only on retrieved context
6. **Context Maintenance**: Conversation history preserved for follow-up questions

## Key Features

### Evidence-Based Answers
- Only answers from PDF content
- Explicitly states when information isn't found
- Never invents quotes or sources

### Conversational Context
- Understands references like "he", "that", "earlier"
- Maintains conversation flow
- Supports comparative questions

### Source Citations
- Every quote includes page number
- Multiple sources shown when relevant
- Traceable back to original text

## Testing

The system handles various question types:
- Direct questions: "Who is Abraham?"
- Follow-up references: "Where does he go?"
- Quote requests: "Quote the exact text"
- Comparisons: "Compare these two promises"
- Contextual pronouns: "What did you mean by that?"

## Limitations

- Only uses OpenAI API (as required)
- Answers limited to PDF content
- Requires API credits for embeddings and completions

## License

MIT License

## Contributing

Contributions welcome! Please open an issue or PR.