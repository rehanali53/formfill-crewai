"""
=============================================================================
LLM CONFIGURATION
=============================================================================
This file configures the Large Language Model (LLM) for our agents.

WHAT'S HAPPENING HERE:
1. Import the LLM class from CrewAI
2. Load API keys from environment variables (for security)
3. Create an LLM instance that connects to MiniMax M2.1 via OpenRouter

WHY OPENROUTER?
- OpenRouter is a unified API that gives access to many LLMs
- MiniMax M2.1 is fast and cost-effective for structured data tasks
- You get free credits when you sign up!
=============================================================================
"""

import os
from dotenv import load_dotenv
from crewai.llm import LLM

# Load environment variables from .env file
# This keeps our API keys secure and out of the code
load_dotenv()

# Create the LLM instance
# Using Ollama for local LLM (no API key needed!)
# First run: ollama pull llama3.2
llm = LLM(
    model="openrouter/minimax/minimax-m2.1",
    model="openrouter/meta-llama/llama-3.2-3b-instruct:free",
    api_key=os.environ.get("OPENROUTER_API_KEY")
    #model="ollama/llama3.1:8b",
    #base_url="http://localhost:11434"
)

# You can also use other models by changing the model string:
# - "openrouter/anthropic/claude-3-haiku" (fast, cheap)
# - "openrouter/openai/gpt-4o-mini" (balanced)
# - "openrouter/google/gemini-flash-1.5" (Google's model)
