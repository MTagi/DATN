"""
OpenRouter Provider Implementation
Hỗ trợ nhiều models từ OpenRouter (Gemini, Claude, GPT, Llama, Qwen, v.v.)
"""
import os
from typing import Any, Dict, Optional
from ..basellm import BaseLLM
from langchain_openai import ChatOpenAI
try:
    from langchain_core.caches import BaseCache  # noqa: F401
    from langchain_core.callbacks import Callbacks  # noqa: F401
    ChatOpenAI.model_rebuild(_types_namespace={"BaseCache": BaseCache, "Callbacks": Callbacks})
except Exception:
    pass
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import PydanticOutputParser


class OpenRouterProvider(BaseLLM):
    """
    OpenRouter LLM Provider - Truy cập nhiều models qua một API

    Supported models (examples):
        - google/gemini-2.0-flash-001
        - google/gemini-pro-1.5
        - anthropic/claude-3.5-sonnet
        - openai/gpt-4o
        - openai/gpt-4o-mini
        - meta-llama/llama-3.3-70b-instruct
        - qwen/qwen-2.5-72b-instruct
        - mistralai/mixtral-8x7b-instruct
        - v.v.
    """

    # Recommended models với giá và tốc độ khác nhau
    RECOMMENDED_MODELS = {
        # Fast & Cheap
        "gemini-flash": "google/gemini-2.0-flash-001",
        "gpt-4o-mini": "openai/gpt-4o-mini",

        # Balanced
        "gemini-pro": "google/gemini-pro-1.5",
        "gpt-4o": "openai/gpt-4o",
        "llama-70b": "meta-llama/llama-3.3-70b-instruct",
        "qwen-72b": "qwen/qwen-2.5-72b-instruct",

        # Advanced
        "claude-sonnet": "anthropic/claude-3.5-sonnet",
        "claude-opus": "anthropic/claude-3-opus",

        # Specialized
        "mixtral": "mistralai/mixtral-8x7b-instruct",
        "deepseek": "deepseek/deepseek-chat",
    }

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://openrouter.ai/api/v1",
        model_name: str = "google/gemini-2.0-flash-001",
        **kwargs
    ):
        """
        Khởi tạo OpenRouter provider

        Args:
            api_key: OpenRouter API key
            base_url: Base URL của OpenRouter
            model_name: Tên model (full path hoặc shorthand)
                       Examples:
                       - "google/gemini-2.0-flash-001" (full)
                       - "gemini-flash" (shorthand)
            **kwargs: Các tham số khác
        """
        # Resolve model name nếu dùng shorthand
        if model_name in self.RECOMMENDED_MODELS:
            model_name = self.RECOMMENDED_MODELS[model_name]

        super().__init__(api_key=api_key, model_name=model_name, **kwargs)

        if api_key is None:
            api_key = os.getenv("OPENROUTER_API_KEY")

        self.api_key = api_key
        self.base_url = base_url or "https://openrouter.ai/api/v1"
        self.model_name = model_name
        self.parameters = kwargs.get('parameters', {
            'temperature': 0.7,
            'max_tokens': 4096
        })

        # Set environment variable cho OpenAI API (OpenRouter compatible)
        if self.api_key:
            os.environ["OPENAI_API_KEY"] = self.api_key

        # Khởi tạo model
        self._init_model()

    def _init_model(self):
        """Khởi tạo hoặc reset model"""
        try:
            self.llm = ChatOpenAI(
                model=self.model_name,
                api_key=self.api_key,
                base_url=self.base_url,
                **self.parameters
            )
        except Exception as e:
            raise Exception(f"Failed to initialize OpenRouter model '{self.model_name}': {str(e)}")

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
            raise Exception(f"OpenRouterProvider ({self.model_name}) get_response failed: {str(e)}")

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
            if hasattr(self.llm, "with_structured_output"):
                structured_llm = self.llm.with_structured_output(struct)
                response = structured_llm.invoke(prompt)
                self.reset()
                # Convert Pydantic object to dict for compatibility
                return response.model_dump() if hasattr(response, 'model_dump') else response

            parser = PydanticOutputParser(pydantic_object=struct)
            prompt_with_format = f"{prompt}\n\n{parser.get_format_instructions()}"
            response = self.llm.invoke(prompt_with_format)
            self.reset()
            parsed = parser.parse(response.content if hasattr(response, "content") else response)
            return parsed.model_dump() if hasattr(parsed, "model_dump") else parsed
        except Exception as e:
            self.reset()
            raise Exception(f"OpenRouterProvider ({self.model_name}) structured output failed: {str(e)}")

    def get_response_with_image(self, prompt: str, image_url: str) -> str:
        """
        Lấy response từ OpenRouter model với image URL (vision/multimodal).

        Args:
            prompt: Câu hỏi/prompt đầu vào
            image_url: URL của ảnh (http URL hoặc base64 data URL)

        Returns:
            str: Response text từ LLM
        """
        try:
            message = HumanMessage(
                content=[
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
            )
            response = self.llm.invoke([message])
            return response.content
        except Exception as e:
            raise Exception(f"OpenRouterProvider ({self.model_name}) vision failed: {str(e)}")

    def get_response_with_image_structured(
        self,
        prompt: str,
        image_url: str,
        struct
    ) -> Dict[str, Any]:
        """
        Lấy structured response từ OpenRouter với image URL.

        Args:
            prompt: Câu hỏi/prompt đầu vào
            image_url: URL của ảnh (http URL hoặc base64 data URL)
            struct: Cấu trúc output mong muốn (Pydantic model)

        Returns:
            Dict[str, Any]: Response có cấu trúc
        """
        try:
            if hasattr(self.llm, "with_structured_output"):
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

            parser = PydanticOutputParser(pydantic_object=struct)
            message = HumanMessage(
                content=[
                    {"type": "text", "text": f"{prompt}\n\n{parser.get_format_instructions()}"},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
            )
            response = self.llm.invoke([message])
            self.reset()
            parsed = parser.parse(response.content if hasattr(response, "content") else response)
            return parsed.model_dump() if hasattr(parsed, "model_dump") else parsed
        except Exception as e:
            self.reset()
            raise Exception(f"OpenRouterProvider ({self.model_name}) vision structured output failed: {str(e)}")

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
            os.environ["OPENAI_API_KEY"] = self.api_key
        self._init_model()

    def switch_model(self, model_name: str):
        """
        Chuyển sang model khác trong OpenRouter

        Args:
            model_name: Tên model mới (full path hoặc shorthand)
        """
        # Resolve shorthand nếu có
        if model_name in self.RECOMMENDED_MODELS:
            model_name = self.RECOMMENDED_MODELS[model_name]

        self.model_name = model_name
        self._init_model()

    @classmethod
    def list_recommended_models(cls) -> Dict[str, str]:
        """
        Liệt kê các models được recommend

        Returns:
            Dict[shorthand, full_model_path]
        """
        return cls.RECOMMENDED_MODELS.copy()
