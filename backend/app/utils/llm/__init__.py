"""
LLM Module - Quản lý nhiều LLM providers với fallback tự động

Example usage:
    from app.utils.llm import LLMManager

    # Sử dụng với fallback tự động
    manager = LLMManager()
    response = manager.get_response("Hello, how are you?")

    # Sử dụng provider cụ thể
    from app.utils.llm import GeminiProvider
    llm = GeminiProvider()
    response = llm.get_response("Hello!")
"""

# Base class
from .basellm import BaseLLM

# Exceptions
from .exceptions import (
    LLMException,
    LLMProviderError,
    NoAvailableProviderError,
    InvalidStructureError,
    APIKeyMissingError
)

# Config
from .config import LLMConfig, ProviderConfig

# Providers (chỉ 3 providers chính)
from .providers.gemini_provider import GeminiProvider
from .providers.openrouter_provider import OpenRouterProvider
from .providers.openai_provider import OpenAIProvider

# Manager
from .manager import LLMManager

__all__ = [
    # Base
    'BaseLLM',

    # Exceptions
    'LLMException',
    'LLMProviderError',
    'NoAvailableProviderError',
    'InvalidStructureError',
    'APIKeyMissingError',

    # Config
    'LLMConfig',
    'ProviderConfig',

    # Providers (chỉ 3 providers chính)
    'GeminiProvider',
    'OpenRouterProvider',
    'OpenAIProvider',

    # Manager
    'LLMManager',
]

__version__ = '1.0.0'
