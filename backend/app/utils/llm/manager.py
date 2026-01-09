"""
LLM Manager with automatic fallback mechanism
"""
import time
import logging
from typing import Any, Dict, List, Optional, Type
from .basellm import BaseLLM
from .exceptions import (
    LLMProviderError,
    NoAvailableProviderError,
    LLMException
)
from .config import LLMConfig, MAX_RETRY_PER_PROVIDER, FALLBACK_ENABLED, RETRY_DELAY

# Import các providers (chỉ 3 providers chính)
from .providers.gemini_provider import GeminiProvider
from .providers.openrouter_provider import OpenRouterProvider
from .providers.openai_provider import OpenAIProvider


# Thiết lập logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LLMManager:
    """
    Quản lý nhiều LLM providers với khả năng fallback tự động
    """

    # Mapping tên provider với class (chỉ 3 providers chính)
    PROVIDER_CLASSES = {
        "GeminiProvider": GeminiProvider,
        "OpenRouterProvider": OpenRouterProvider,
        "OpenAIProvider": OpenAIProvider,
    }

    def __init__(
        self,
        preferred_providers: Optional[List[str]] = None,
        fallback_enabled: bool = FALLBACK_ENABLED,
        max_retry: int = MAX_RETRY_PER_PROVIDER,
        retry_delay: float = RETRY_DELAY
    ):
        """
        Khởi tạo LLM Manager

        Args:
            preferred_providers: List tên providers theo thứ tự ưu tiên
                                 Nếu None, sẽ dùng từ LLMConfig
            fallback_enabled: Có cho phép fallback hay không
            max_retry: Số lần retry tối đa cho mỗi provider
            retry_delay: Thời gian chờ giữa các retry (giây)
        """
        self.fallback_enabled = fallback_enabled
        self.max_retry = max_retry
        self.retry_delay = retry_delay

        # Xác định thứ tự providers
        if preferred_providers is None:
            self.provider_order = LLMConfig.get_enabled_providers()
        else:
            self.provider_order = preferred_providers

        # Khởi tạo providers
        self.providers: Dict[str, BaseLLM] = {}
        self.current_provider_name: Optional[str] = None
        self.current_provider: Optional[BaseLLM] = None
        self.failed_providers: List[str] = []

        # Khởi tạo provider đầu tiên
        self._init_next_provider()

    def _init_provider(self, provider_name: str) -> Optional[BaseLLM]:
        """
        Khởi tạo một provider cụ thể

        Args:
            provider_name: Tên provider

        Returns:
            BaseLLM instance hoặc None nếu thất bại
        """
        try:
            # Lấy class của provider
            provider_class = self.PROVIDER_CLASSES.get(provider_name)
            if provider_class is None:
                logger.warning(f"Provider '{provider_name}' không tồn tại")
                return None

            # Lấy config
            config = LLMConfig.get_provider_config(provider_name)
            if config is None or not config.enabled:
                logger.warning(f"Provider '{provider_name}' bị disabled hoặc không có config")
                return None

            # Khởi tạo provider
            provider = provider_class(
                api_key=config.api_key,
                model_name=config.model_name,
                base_url=config.base_url if hasattr(config, 'base_url') and config.base_url else None,
                parameters=config.parameters
            )

            logger.info(f"✓ Đã khởi tạo provider: {provider_name}")
            return provider

        except Exception as e:
            logger.error(f"✗ Lỗi khởi tạo provider '{provider_name}': {str(e)}")
            return None

    def _init_next_provider(self) -> bool:
        """
        Khởi tạo provider tiếp theo trong danh sách

        Returns:
            bool: True nếu khởi tạo thành công, False nếu hết providers
        """
        for provider_name in self.provider_order:
            if provider_name in self.failed_providers:
                continue

            if provider_name not in self.providers:
                provider = self._init_provider(provider_name)
                if provider:
                    self.providers[provider_name] = provider

            if provider_name in self.providers:
                self.current_provider_name = provider_name
                self.current_provider = self.providers[provider_name]
                logger.info(f"→ Chuyển sang provider: {provider_name}")
                return True

        return False

    def _handle_provider_failure(self, provider_name: str, error: Exception):
        """
        Xử lý khi một provider fail

        Args:
            provider_name: Tên provider bị lỗi
            error: Exception được raise
        """
        logger.warning(f"⚠ Provider '{provider_name}' failed: {str(error)}")

        if provider_name not in self.failed_providers:
            self.failed_providers.append(provider_name)

        if self.fallback_enabled:
            # Thử chuyển sang provider tiếp theo
            if not self._init_next_provider():
                # Hết providers
                raise NoAvailableProviderError(self.failed_providers)
        else:
            raise LLMProviderError(provider_name, error)

    def get_response(self, prompt: str, retry: int = 0) -> str:
        """
        Lấy response từ LLM với fallback tự động

        Args:
            prompt: Câu hỏi/prompt đầu vào
            retry: Số lần đã retry (dùng nội bộ)

        Returns:
            str: Response text từ LLM

        Raises:
            NoAvailableProviderError: Khi tất cả providers đều fail
            LLMProviderError: Khi provider fail và fallback bị tắt
        """
        if self.current_provider is None:
            raise NoAvailableProviderError(self.failed_providers)

        try:
            logger.info(f"📤 Gửi request tới {self.current_provider_name}")
            response = self.current_provider.get_response(prompt)
            logger.info(f"📥 Nhận response thành công từ {self.current_provider_name}")
            return response

        except Exception as e:
            logger.error(f"❌ Lỗi từ {self.current_provider_name}: {str(e)}")

            # Retry với cùng provider
            if retry < self.max_retry:
                logger.info(f"🔄 Retry {retry + 1}/{self.max_retry} cho {self.current_provider_name}")
                time.sleep(self.retry_delay)
                return self.get_response(prompt, retry + 1)

            # Hết retry, chuyển provider
            current_failed = self.current_provider_name
            self._handle_provider_failure(current_failed, e)

            # Thử với provider mới (recursive call)
            return self.get_response(prompt, retry=0)

    def get_response_with_structure(
        self,
        prompt: str,
        struct,
        retry: int = 0
    ) -> Dict[str, Any]:
        """
        Lấy structured response từ LLM với fallback tự động

        Args:
            prompt: Câu hỏi/prompt đầu vào
            struct: Cấu trúc output mong muốn (Pydantic model)
            retry: Số lần đã retry (dùng nội bộ)

        Returns:
            Dict[str, Any]: Response có cấu trúc

        Raises:
            NoAvailableProviderError: Khi tất cả providers đều fail
            LLMProviderError: Khi provider fail và fallback bị tắt
        """
        if self.current_provider is None:
            raise NoAvailableProviderError(self.failed_providers)

        try:
            logger.info(f"📤 Gửi structured request tới {self.current_provider_name}")
            response = self.current_provider.get_response_with_structure(prompt, struct)
            logger.info(f"📥 Nhận structured response thành công từ {self.current_provider_name}")
            return response

        except Exception as e:
            logger.error(f"❌ Lỗi từ {self.current_provider_name}: {str(e)}")

            # Retry với cùng provider
            if retry < self.max_retry:
                logger.info(f"🔄 Retry {retry + 1}/{self.max_retry} cho {self.current_provider_name}")
                time.sleep(self.retry_delay)
                return self.get_response_with_structure(prompt, struct, retry + 1)

            # Hết retry, chuyển provider
            current_failed = self.current_provider_name
            self._handle_provider_failure(current_failed, e)

            # Thử với provider mới (recursive call)
            return self.get_response_with_structure(prompt, struct, retry=0)

    def set_parameters(self, **kwargs):
        """
        Cập nhật parameters cho provider hiện tại

        Args:
            **kwargs: Các tham số cần update
        """
        if self.current_provider:
            self.current_provider.set_parameters(**kwargs)
            logger.info(f"Updated parameters for {self.current_provider_name}")

    def reset_current_provider(self):
        """Reset provider hiện tại"""
        if self.current_provider:
            self.current_provider.reset()
            logger.info(f"Reset {self.current_provider_name}")

    def reset_all_providers(self):
        """Reset tất cả providers và failed list"""
        self.failed_providers = []
        for provider in self.providers.values():
            provider.reset()
        self._init_next_provider()
        logger.info("Reset all providers")

    def get_current_provider_info(self) -> Dict[str, Any]:
        """
        Lấy thông tin provider hiện tại

        Returns:
            Dict với thông tin provider
        """
        if self.current_provider:
            return {
                **self.current_provider.get_provider_info(),
                "failed_providers": self.failed_providers,
                "available_providers": [
                    p for p in self.provider_order
                    if p not in self.failed_providers
                ]
            }
        return {
            "provider": None,
            "failed_providers": self.failed_providers,
            "available_providers": []
        }

    def force_provider(self, provider_name: str):
        """
        Bắt buộc sử dụng một provider cụ thể

        Args:
            provider_name: Tên provider muốn dùng

        Raises:
            ValueError: Nếu provider không tồn tại hoặc không khả dụng
        """
        if provider_name not in self.PROVIDER_CLASSES:
            raise ValueError(f"Provider '{provider_name}' không tồn tại")

        if provider_name not in self.providers:
            provider = self._init_provider(provider_name)
            if provider:
                self.providers[provider_name] = provider
            else:
                raise ValueError(f"Không thể khởi tạo provider '{provider_name}'")

        self.current_provider_name = provider_name
        self.current_provider = self.providers[provider_name]

        # Remove from failed list nếu có
        if provider_name in self.failed_providers:
            self.failed_providers.remove(provider_name)

        logger.info(f"→ Bắt buộc sử dụng provider: {provider_name}")

    def get_response_with_image(
        self,
        prompt: str,
        image_url: str,
        retry: int = 0
    ) -> str:
        """
        Lấy response từ LLM với image URL (vision/multimodal) và fallback tự động

        Args:
            prompt: Câu hỏi/prompt đầu vào
            image_url: URL của ảnh (http URL hoặc base64 data URL)
            retry: Số lần đã retry (dùng nội bộ)

        Returns:
            str: Response text từ LLM

        Raises:
            NoAvailableProviderError: Khi tất cả providers đều fail
            LLMProviderError: Khi provider fail và fallback bị tắt
        """
        if self.current_provider is None:
            raise NoAvailableProviderError(self.failed_providers)

        try:
            logger.info(f"📤 Gửi vision request tới {self.current_provider_name}")
            response = self.current_provider.get_response_with_image(prompt, image_url)
            logger.info(f"📥 Nhận vision response thành công từ {self.current_provider_name}")
            return response

        except NotImplementedError as e:
            # Provider không hỗ trợ vision, thử provider khác
            logger.warning(f"⚠ Provider '{self.current_provider_name}' không hỗ trợ vision")
            current_failed = self.current_provider_name
            self._handle_provider_failure(current_failed, e)
            return self.get_response_with_image(prompt, image_url, retry=0)

        except Exception as e:
            logger.error(f"❌ Lỗi từ {self.current_provider_name}: {str(e)}")

            # Retry với cùng provider
            if retry < self.max_retry:
                logger.info(f"🔄 Retry {retry + 1}/{self.max_retry} cho {self.current_provider_name}")
                time.sleep(self.retry_delay)
                return self.get_response_with_image(prompt, image_url, retry + 1)

            # Hết retry, chuyển provider
            current_failed = self.current_provider_name
            self._handle_provider_failure(current_failed, e)

            # Thử với provider mới (recursive call)
            return self.get_response_with_image(prompt, image_url, retry=0)

    def get_response_with_image_structured(
        self,
        prompt: str,
        image_url: str,
        struct,
        retry: int = 0
    ) -> Dict[str, Any]:
        """
        Lấy structured response từ LLM với image URL và fallback tự động

        Args:
            prompt: Câu hỏi/prompt đầu vào
            image_url: URL của ảnh (http URL hoặc base64 data URL)
            struct: Cấu trúc output mong muốn (Pydantic model)
            retry: Số lần đã retry (dùng nội bộ)

        Returns:
            Dict[str, Any]: Response có cấu trúc

        Raises:
            NoAvailableProviderError: Khi tất cả providers đều fail
            LLMProviderError: Khi provider fail và fallback bị tắt
        """
        if self.current_provider is None:
            raise NoAvailableProviderError(self.failed_providers)

        try:
            logger.info(f"📤 Gửi vision structured request tới {self.current_provider_name}")
            response = self.current_provider.get_response_with_image_structured(
                prompt, image_url, struct
            )
            logger.info(f"📥 Nhận vision structured response thành công từ {self.current_provider_name}")
            return response

        except NotImplementedError as e:
            # Provider không hỗ trợ vision, thử provider khác
            logger.warning(f"⚠ Provider '{self.current_provider_name}' không hỗ trợ vision")
            current_failed = self.current_provider_name
            self._handle_provider_failure(current_failed, e)
            return self.get_response_with_image_structured(prompt, image_url, struct, retry=0)

        except Exception as e:
            logger.error(f"❌ Lỗi từ {self.current_provider_name}: {str(e)}")

            # Retry với cùng provider
            if retry < self.max_retry:
                logger.info(f"🔄 Retry {retry + 1}/{self.max_retry} cho {self.current_provider_name}")
                time.sleep(self.retry_delay)
                return self.get_response_with_image_structured(prompt, image_url, struct, retry + 1)

            # Hết retry, chuyển provider
            current_failed = self.current_provider_name
            self._handle_provider_failure(current_failed, e)

            # Thử với provider mới (recursive call)
            return self.get_response_with_image_structured(prompt, image_url, struct, retry=0)
