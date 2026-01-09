"""
Google Gemini Provider Implementation
Sử dụng Google Gemini API chính thức thông qua LangChain
"""
import os
from typing import Any, Dict
from ..basellm import BaseLLM
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage


class GeminiProvider(BaseLLM):
    """
    Google Gemini LLM Provider (API chính thức từ Google)

    Supported models:
        - gemini-2.0-flash-exp (newest, fastest)
        - gemini-1.5-pro
        - gemini-1.5-flash
        - gemini-1.0-pro
    """

    def __init__(
        self,
        api_key: str = None,
        model_name: str = "gemini-1.5-flash",
        **kwargs
    ):
        """
        Khởi tạo Google Gemini provider

        Args:
            api_key: Google API key (GOOGLE_API_KEY hoặc GEMINI_API_KEY)
            model_name: Tên model Gemini
            **kwargs: Các tham số khác
        """
        super().__init__(api_key=api_key, model_name=model_name, **kwargs)

        if api_key is None:
            # Thử tìm từ env với nhiều tên khác nhau
            api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

        self.api_key = api_key
        self.model_name = model_name
        self.parameters = kwargs.get('parameters', {
            'temperature': 0.7,
            'max_tokens': 4096
        })

        # Set environment variable cho Google API
        if self.api_key:
            os.environ["GOOGLE_API_KEY"] = self.api_key

        # Khởi tạo model
        self._init_model()

    def _init_model(self):
        """Khởi tạo hoặc reset model"""
        try:
            # Sử dụng langchain-google-genai
            self.llm = ChatGoogleGenerativeAI(
                model=self.model_name,
                google_api_key=self.api_key,
                **self.parameters
            )
        except Exception as e:
            raise Exception(f"Failed to initialize Google Gemini model: {str(e)}")

    def get_response(self, prompt: str) -> str:
        """
        Lấy response text đơn giản từ prompt.

        Args:
            prompt: Câu hỏi/prompt đầu vào

        Returns:
            str: Response text từ LLM
        """
        try:
            response = self.llm.invoke(prompt)
            return response.content
        except Exception as e:
            raise Exception(f"GeminiProvider get_response failed: {str(e)}")

    def get_response_with_structure(self, prompt: str, struct) -> Dict[str, Any]:
        """
        Lấy response có cấu trúc dạng dict từ prompt.

        Args:
            prompt: Câu hỏi/prompt đầu vào
            struct: Cấu trúc output mong muốn (Pydantic model)

        Returns:
            Dict[str, Any]: Response có cấu trúc
        """
        try:
            structured_llm = self.llm.with_structured_output(struct)
            response = structured_llm.invoke(prompt)
            self.reset()
            # Convert Pydantic object to dict for compatibility
            return response.model_dump() if hasattr(response, 'model_dump') else response
        except Exception as e:
            self.reset()
            raise Exception(f"GeminiProvider structured output failed: {str(e)}")

    def set_parameters(self, **kwargs):
        """
        Cập nhật các tham số model như temperature, max_tokens, ...

        Args:
            **kwargs: Các tham số cần update
        """
        self.parameters.update(kwargs)
        # Reset lại model với parameters mới
        self._init_model()

    def reset(self):
        """
        Reset trạng thái hoặc cache của model.
        """
        if self.api_key:
            os.environ["GOOGLE_API_KEY"] = self.api_key
        self._init_model()

    def get_response_with_image(self, prompt: str, image_url: str) -> str:
        """
        Lấy response từ Gemini với image URL (vision/multimodal).

        Args:
            prompt: Câu hỏi/prompt đầu vào
            image_url: URL của ảnh (http URL hoặc base64 data URL)

        Returns:
            str: Response text từ LLM
        """
        try:
            # Tạo message với image
            message = HumanMessage(
                content=[
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
            )

            response = self.llm.invoke([message])
            return response.content
        except Exception as e:
            raise Exception(f"GeminiProvider vision failed: {str(e)}")

    def get_response_with_image_structured(
        self,
        prompt: str,
        image_url: str,
        struct
    ) -> Dict[str, Any]:
        """
        Lấy structured response từ Gemini với image URL.

        Args:
            prompt: Câu hỏi/prompt đầu vào
            image_url: URL của ảnh (http URL hoặc base64 data URL)
            struct: Cấu trúc output mong muốn (Pydantic model)

        Returns:
            Dict[str, Any]: Response có cấu trúc
        """
        try:
            # Tạo message với image
            message = HumanMessage(
                content=[
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
            )

            structured_llm = self.llm.with_structured_output(struct)
            response = structured_llm.invoke([message])
            self.reset()
            # Convert Pydantic object to dict for compatibility
            return response.model_dump() if hasattr(response, 'model_dump') else response
        except Exception as e:
            self.reset()
            raise Exception(f"GeminiProvider vision structured output failed: {str(e)}")
