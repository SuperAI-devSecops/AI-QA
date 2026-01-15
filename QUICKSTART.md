# Quick Start Guide

## Setup (5 minutes)

1. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

2. **Set up your API key**:
Create a `.env` file:
```bash
echo "OPENAI_API_KEY=your-key-here" > .env
```

3. **Add the PDF**:
Place `hebrew_bible.pdf` in the `data/` folder

4. **Run the application**:
```bash
python run.py
```

5. **Open your browser**:
Navigate to http://localhost:5000

## First Time Running

The first run will:
- Process the PDF (takes 2-3 minutes)
- Generate embeddings
- Create vector database

Subsequent runs will use the cached database and start instantly.

## Try These Example Questions

1. "Who is Abraham?"
2. "Where does he travel to?"
3. "What promises does God make to him?"
4. "Quote the exact words about the land promise"
5. "Compare that to what you mentioned earlier about descendants"

## Troubleshooting

**"PDF not found"**: Place `hebrew_bible.pdf` in `data/` directory

**"API key error"**: Check your `.env` file has valid OpenAI API key

**"Port already in use"**: Change port in `run.py`: `run_web_interface(port=5001)`