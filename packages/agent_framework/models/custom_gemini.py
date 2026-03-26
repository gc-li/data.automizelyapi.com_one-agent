from functools import cached_property

from google.adk.models.google_llm import Gemini
from google.genai import Client as GeminiClient
from google.genai.types import HttpOptions as GeminiHttpOptions


class CustomGemini(Gemini):
    def __init__(self, model: str, base_url: str, api_key: str, **kwargs):
        """Initialize CustomGemini.

        Args:
            model: Model identifier (e.g., 'gemini-2.5-flash')
            base_url: Base URL for the Gemini API proxy
            api_key: API key for authentication
        """

        super().__init__()
        self.model = model
        self._base_url = base_url
        self._api_key = api_key

    @cached_property
    def api_client(self) -> GeminiClient:
        http_options = GeminiHttpOptions(base_url=self._base_url)

        return GeminiClient(api_key=self._api_key, http_options=http_options)
