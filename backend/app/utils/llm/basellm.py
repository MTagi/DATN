"""
Base LLM Abstract Class
Định nghĩa interface chung cho tất cả LLM providers
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BaseLLM(ABC):
    """
    Abstract base class cho tất cả LLM providers.
    Mọi implementation phải kế thừa class này và implement các method bắt buộc.
    """

    def __init__(self, api_key: Optional[str] = None, **kwargs):
        """
        Khởi tạo LLM provider

        Args:
            api_key: API key cho provider
            **kwargs: Các tham số tùy chỉnh khác
        """
        self.api_key = api_key
        self.llm = None
        self.model_name = kwargs.get('model_name', 'unknown')
        self.provider_name = self.__class__.__name__

    @abstractmethod
    def get_response(self, prompt: str) -> str:
        """
        Lấy response text đơn giản từ prompt.

        Args:
            prompt: Câu hỏi/prompt đầu vào

        Returns:
            str: Response text từ LLM

        Raises:
            Exception: Khi có lỗi xảy ra với LLM
        """
        pass

    @abstractmethod
    def get_response_with_structure(self, prompt: str, struct) -> Dict[str, Any]:
        """
        Lấy response có cấu trúc dạng dict từ prompt.

        Args:
            prompt: Câu hỏi/prompt đầu vào
            struct: Cấu trúc output mong muốn (Pydantic model hoặc schema)

        Returns:
            Dict[str, Any]: Response có cấu trúc

        Raises:
            Exception: Khi có lỗi xảy ra với LLM
        """
        pass

    def get_response_with_image(self, prompt: str, image_url: str) -> str:
        """
        Lấy response từ LLM với image URL (vision/multimodal).

        Default implementation - providers có thể override nếu cần

        Args:
            prompt: Câu hỏi/prompt đầu vào
            image_url: URL của ảnh (có thể là http URL hoặc base64 data URL)

        Returns:
            str: Response text từ LLM

        Raises:
            NotImplementedError: Nếu provider không hỗ trợ vision
            Exception: Khi có lỗi xảy ra với LLM
        """
        raise NotImplementedError(f"{self.provider_name} does not support vision/image input")

    def get_response_with_image_structured(
        self,
        prompt: str,
        image_url: str,
        struct
    ) -> Dict[str, Any]:
        """
        Lấy structured response từ LLM với image URL.

        Default implementation - providers có thể override nếu cần

        Args:
            prompt: Câu hỏi/prompt đầu vào
            image_url: URL của ảnh (có thể là http URL hoặc base64 data URL)
            struct: Cấu trúc output mong muốn (Pydantic model)

        Returns:
            Dict[str, Any]: Response có cấu trúc

        Raises:
            NotImplementedError: Nếu provider không hỗ trợ vision
            Exception: Khi có lỗi xảy ra với LLM
        """
        raise NotImplementedError(f"{self.provider_name} does not support vision/image input with structure")

    @abstractmethod
    def set_parameters(self, **kwargs):
        """
        Cập nhật các tham số model như temperature, max_tokens, ...

        Args:
            **kwargs: Các tham số cần update
                - temperature: float (0.0 - 1.0)
                - max_tokens: int
                - top_p: float
                - top_k: int
                - ...
        """
        pass

    @abstractmethod
    def reset(self):
        """
        Reset trạng thái hoặc cache của model nếu cần.
        Khôi phục về trạng thái ban đầu.
        """
        pass

    def is_available(self) -> bool:
        """
        Kiểm tra xem provider có sẵn sàng sử dụng không.

        Returns:
            bool: True nếu provider sẵn sàng, False nếu không
        """
        try:
            if self.llm is None:
                return False
            # Test với một prompt đơn giản
            test_response = self.get_response("test")
            return test_response is not None
        except Exception:
            return False

    def get_provider_info(self) -> Dict[str, str]:
        """
        Lấy thông tin về provider hiện tại.

        Returns:
            Dict[str, str]: Thông tin provider
        """
        return {
            "provider": self.provider_name,
            "model": self.model_name,
            "has_api_key": self.api_key is not None
        }

    def __str__(self) -> str:
        return f"{self.provider_name}(model={self.model_name})"

    def __repr__(self) -> str:
        return self.__str__()
