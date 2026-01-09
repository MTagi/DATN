"""
Configuration cho LLM module
Định nghĩa thứ tự ưu tiên và cấu hình cho các providers
"""
import os
from typing import Dict, List, Any
from dataclasses import dataclass, field


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


def _env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None or value.strip() == "":
        return default
    try:
        return float(value)
    except ValueError:
        return default


@dataclass
class ProviderConfig:
    """Cấu hình cho một LLM provider"""
    name: str
    api_key: str = None
    base_url: str = None
    model_name: str = None
    enabled: bool = True
    priority: int = 0  # Số càng nhỏ càng ưu tiên cao
    parameters: Dict[str, Any] = field(default_factory=dict)


class LLMConfig:
    """
    Quản lý cấu hình cho tất cả LLM providers

    ⭐ THAY ĐỔI THỨ TỰ ƯU TIÊN:
    Chỉnh sửa PROVIDER_PRIORITY_ORDER bên dưới
    """

    # ========================================================================
    # 🔧 THAY ĐỔI THỨ TỰ ƯU TIÊN TẠI ĐÂY
    # ========================================================================
    # Provider đầu tiên = ưu tiên cao nhất
    # Provider cuối cùng = ưu tiên thấp nhất (fallback cuối)

    PROVIDER_PRIORITY_ORDER = [
        "OpenRouterProvider",    # ONLY OpenRouter (no fallback)
    ]

    # ========================================================================
    # Hoặc thay đổi qua environment variable:
    # export LLM_PRIORITY_ORDER="OpenAIProvider,GeminiProvider,OpenRouterProvider"
    # ========================================================================

    @classmethod
    def get_priority_order(cls) -> List[str]:
        """
        Lấy thứ tự ưu tiên từ env hoặc config mặc định

        Returns:
            List[str]: Danh sách providers theo thứ tự ưu tiên
        """
        # Ưu tiên env variable nếu có
        env_order = os.getenv("LLM_PRIORITY_ORDER")
        if env_order:
            return [p.strip() for p in env_order.split(",")]

        # Dùng config mặc định
        return cls.PROVIDER_PRIORITY_ORDER.copy()

    # ========================================================================
    # CẤU HÌNH CHI TIẾT CHO TỪNG PROVIDER
    # ========================================================================

    DEFAULT_TEMPERATURE = _env_float("LLM_TEMPERATURE", 0.7)
    DEFAULT_MAX_TOKENS = _env_int("LLM_MAX_TOKENS", 4096)
    GEMINI_API_KEY = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    GEMINI_MODEL_NAME = os.getenv("GEMINI_MODEL_NAME", "gemini-2.0-flash-exp")
    OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
    OPENROUTER_MODEL_NAME = (
        os.getenv("OPENROUTER_MODEL_NAME")
        or os.getenv("OPENROUTER_GEMINI_MODEL")
        or "google/gemini-2.0-flash-001"
    )
    OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME", "gpt-4o-mini")

    DEFAULT_CONFIGS = {
        # 1. Google Gemini (API chính thức từ Google)
        "GeminiProvider": ProviderConfig(
            name="GeminiProvider",
            api_key=GEMINI_API_KEY,
            base_url=None,  # Không cần base_url cho Google API
            model_name=GEMINI_MODEL_NAME,  # Gemini 2.0 Flash (newest)
            priority=0,  # Được set tự động từ PROVIDER_PRIORITY_ORDER
            enabled=(
                bool(GEMINI_API_KEY)
                and not _env_bool("DISABLE_GEMINI", False)
            ),
            parameters={
                "temperature": DEFAULT_TEMPERATURE,
                "max_tokens": DEFAULT_MAX_TOKENS,
            }
        ),

        # 2. OpenRouter multi-model (sử dụng OpenAI config + custom base_url)
        "OpenRouterProvider": ProviderConfig(
            name="OpenRouterProvider",
            api_key=OPENROUTER_API_KEY,
            base_url=OPENROUTER_BASE_URL,  # OpenRouter base URL
            model_name=OPENROUTER_MODEL_NAME,  # Default model
            priority=1,  # Được set tự động từ PROVIDER_PRIORITY_ORDER
            enabled=(
                bool(OPENROUTER_API_KEY)
                and not _env_bool("DISABLE_OPENROUTER", False)
            ),
            parameters={
                "temperature": DEFAULT_TEMPERATURE,
                "max_tokens": DEFAULT_MAX_TOKENS,
            }
        ),

        # 3. OpenAI chính thức (không cần base_url)
        "OpenAIProvider": ProviderConfig(
            name="OpenAIProvider",
            api_key=OPENAI_API_KEY,
            base_url=None,  # Dùng default OpenAI URL
            model_name=OPENAI_MODEL_NAME,
            priority=2,  # Được set tự động từ PROVIDER_PRIORITY_ORDER
            enabled=bool(OPENAI_API_KEY) and not _env_bool("DISABLE_OPENAI", False),
            parameters={
                "temperature": DEFAULT_TEMPERATURE,
                "max_tokens": DEFAULT_MAX_TOKENS,
            }
        ),
    }

    @classmethod
    def get_enabled_providers(cls) -> List[str]:
        """
        Lấy danh sách providers được enable, sắp xếp theo priority order

        Returns:
            List[str]: Danh sách tên providers theo thứ tự ưu tiên
        """
        priority_order = cls.get_priority_order()

        # Auto-assign priority dựa trên thứ tự
        for idx, provider_name in enumerate(priority_order):
            if provider_name in cls.DEFAULT_CONFIGS:
                cls.DEFAULT_CONFIGS[provider_name].priority = idx

        # Filter enabled providers và sort theo priority
        enabled = [
            (config.name, config.priority)
            for config in cls.DEFAULT_CONFIGS.values()
            if config.enabled and config.name in priority_order
        ]

        # Sắp xếp theo priority (số nhỏ = ưu tiên cao)
        enabled.sort(key=lambda x: x[1])
        return [name for name, _ in enabled]

    @classmethod
    def get_provider_config(cls, provider_name: str) -> ProviderConfig:
        """
        Lấy cấu hình của một provider

        Args:
            provider_name: Tên provider

        Returns:
            ProviderConfig: Cấu hình provider
        """
        return cls.DEFAULT_CONFIGS.get(provider_name)

    @classmethod
    def update_provider_config(cls, provider_name: str, **kwargs):
        """
        Cập nhật cấu hình của một provider

        Args:
            provider_name: Tên provider
            **kwargs: Các tham số cần update
        """
        if provider_name in cls.DEFAULT_CONFIGS:
            config = cls.DEFAULT_CONFIGS[provider_name]
            for key, value in kwargs.items():
                if hasattr(config, key):
                    setattr(config, key, value)

    @classmethod
    def set_priority_order(cls, order: List[str]):
        """
        Thay đổi thứ tự ưu tiên providers runtime

        Args:
            order: List tên providers theo thứ tự ưu tiên mới

        Example:
            LLMConfig.set_priority_order([
                "OpenAIProvider",
                "GeminiOpenrouter",
                "OpenRouterProvider"
            ])
        """
        cls.PROVIDER_PRIORITY_ORDER = order


# Global settings
MAX_RETRY_PER_PROVIDER = _env_int("LLM_MAX_RETRY", 2)  # Số lần retry mỗi provider
FALLBACK_ENABLED = _env_bool("LLM_FALLBACK_ENABLED", True)  # Bật/tắt fallback
RETRY_DELAY = _env_float("LLM_RETRY_DELAY", 1)  # Thời gian chờ giữa các retry (giây)
