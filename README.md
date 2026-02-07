# 🤖 FormFill CrewAI

AI-powered tax form filling using multi-agent orchestration.

![Demo](demo.gif)

## What It Does

Upload an identity document → AI extracts data → Fills your tax form automatically!

## Tech Stack

- **CrewAI** - Multi-agent framework
- **Datalab** - OCR & form filling API
- **Ollama/OpenRouter** - LLM (local or cloud)
- **Streamlit** - Web interface

## LLM Options

### Option 1: OpenRouter (Cloud)

Use cloud models via OpenRouter:

```python
llm = LLM(
    model="openrouter/meta-llama/llama-3.3-70b-instruct:free",
    api_key=os.environ.get("OPENROUTER_API_KEY")
)
```
### Option 2: Ollama (Local & Free) 🆓

If you have a **GPU with 8GB+ VRAM** (e.g., RTX 3070, 4070, etc.), run LLMs locally:

```bash
# Install Ollama from https://ollama.com
ollama pull llama3.1:8b
```

Then in `src/config.py`:
```python
llm = LLM(
    model="ollama/llama3.1:8b",
    base_url="http://localhost:11434"
)
```

**Benefits:**
- ✅ 100% free
- ✅ Works offline
- ✅ No API key needed
- ✅ Your data stays local

**Free models available at OpenRouter, but have some limitations(rate limit, context length):**
- `openrouter/meta-llama/llama-3.3-70b-instruct:free`
- `openrouter/google/gemini-2.5-pro-exp-03-25:free`
- `openrouter/deepseek/deepseek-chat-v3-0324:free`

## Free Alternatives

| Component | Paid Option | Free Alternative |
|-----------|-------------|------------------|
| LLM | OpenRouter paid | Ollama (local) or OpenRouter free models |
| OCR | Datalab API | [Surya](https://github.com/datalab-to/surya) (open source) |
| Form Fill | Datalab API | PyPDF2 (basic) |

### Surya (Free OCR)

```bash
pip install surya-ocr
```

Surya is open source and does:
- OCR in 90+ languages
- Layout analysis
- Table recognition

## Setup

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Get API Keys

| Service | Link | 
|---------|------|
| OpenRouter (optional) | [openrouter.ai](https://openrouter.ai) |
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
