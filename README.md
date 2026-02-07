# 🤖 FormFill CrewAI

AI-powered tax form filling using multi-agent orchestration.

## What It Does

Upload an identity document → AI extracts data → Fills your tax form automatically!

## Tech Stack

- **CrewAI** - Multi-agent framework
- **Datalab** - OCR & form filling
- **MiniMax M2.1** - LLM (via OpenRouter)
- **Streamlit** - Web interface

## Setup

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Get API Keys (Free!)

| Service | Link | 
|---------|------|
| OpenRouter | [openrouter.ai](https://openrouter.ai) |
| Datalab | [datalab.to](https://www.datalab.to) |

### 3. Configure

```bash
cp .env.example .env
# Add your API keys to .env
```

### 4. Run

**Web UI:**
```bash
streamlit run app.py
```

**CLI:**
```bash
python main.py
```

## Project Structure

```
src/
├── config.py    # LLM setup
├── tools.py     # Datalab tools  
├── agents.py    # AI agents
└── flow.py      # Workflow

schemas/         # Form definitions
app.py           # Web UI
main.py          # CLI
```

## How It Works

1. **Scanner Agent** - Extracts text from documents using OCR
2. **Transformer Agent** - Structures data for form fields
3. **Filler Agent** - Fills the PDF form

## License

MIT