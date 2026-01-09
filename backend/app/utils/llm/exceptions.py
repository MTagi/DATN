"""
Custom exceptions cho LLM module
"""


class LLMException(Exception):
    """Base exception cho tất cả LLM errors"""
    pass


class LLMProviderError(LLMException):
    """Exception khi provider gặp lỗi"""
    def __init__(self, provider_name: str, original_error: Exception):
        self.provider_name = provider_name
        self.original_error = original_error
        super().__init__(f"Provider '{provider_name}' failed: {str(original_error)}")


class NoAvailableProviderError(LLMException):
    """Exception khi không còn provider nào available"""
    def __init__(self, attempted_providers: list):
        self.attempted_providers = attempted_providers
        super().__init__(
            f"All providers failed. Attempted: {', '.join(attempted_providers)}"
        )


class InvalidStructureError(LLMException):
    """Exception khi structure output không hợp lệ"""
    pass


class APIKeyMissingError(LLMException):
    """Exception khi thiếu API key"""
    def __init__(self, provider_name: str):
        self.provider_name = provider_name
        super().__init__(f"API key missing for provider: {provider_name}")
