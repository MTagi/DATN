# LLM Infrastructure Module

## Overview
This module provides a unified interface for interacting with multiple LLM providers with automatic fallback mechanism.

## Supported Providers
- **Gemini** - Google Gemini API (via LangChain)
- **OpenAI** - OpenAI GPT models
- **OpenRouter** - OpenRouter API (access to multiple models)

## Usage

### Using LLMManager (Recommended)
```python
from app.infrastructure.llm import LLMManager

# Initialize manager with fallback
manager = LLMManager()

# Get response (auto-fallback on failure)
response = manager.get_response("Hello, how are you?")
print(response)
```

### Using Specific Provider
```python
from app.infrastructure.llm import GeminiProvider, OpenAIProvider

# Use Gemini
gemini = GeminiProvider()
response = gemini.get_response("Explain quantum computing")

# Use OpenAI
openai = OpenAIProvider()
response = openai.get_response("Write a poem")
```

## Configuration

Set environment variables:
```bash
# Required: At least one API key
GOOGLE_API_KEY=your_gemini_key
OPENAI_API_KEY=your_openai_key
OPENROUTER_API_KEY=your_openrouter_key

# Optional: Customize behavior
FALLBACK_ENABLED=true
MAX_RETRY_PER_PROVIDER=2
RETRY_DELAY=1.0
```

## Architecture

```
app/infrastructure/llm/
├── __init__.py           # Module exports
├── manager.py            # LLMManager with fallback
├── basellm.py            # Base class for all providers
├── config.py             # Configuration settings
├── exceptions.py         # Custom exceptions
└── providers/
    ├── gemini_provider.py
    ├── openai_provider.py
    └── openrouter_provider.py
```

## Fallback Mechanism

The LLMManager automatically tries providers in order:
1. Gemini (fastest, most cost-effective)
2. OpenRouter (fallback, multiple models)
3. OpenAI (reliable fallback)

On failure, it automatically retries with the next provider.

## Error Handling

```python
from app.infrastructure.llm import (
    LLMManager,
    LLMProviderError,
    NoAvailableProviderError
)

try:
    manager = LLMManager()
    response = manager.get_response("Hello")
except NoAvailableProviderError:
    print("All providers failed")
except LLMProviderError as e:
    print(f"Provider error: {e}")
```

## Migration Notes

This module was previously located at `backend/llm/` and has been moved to `app/infrastructure/llm/` to follow Clean Architecture principles.

**Old imports:**
```python
from llm import LLMManager  # ❌ Old
```

**New imports:**
```python
from app.infrastructure.llm import LLMManager  # ✅ New
```
