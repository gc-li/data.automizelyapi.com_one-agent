"""
@Author: k.liang
@File: llm_gateway_client.py
@Time: 2023/10/08
@Desc: LLM Gateway API 连接器
"""
import json

import requests

from core.clients.http_client import HttpClient
from core.configs.config import JSON_CONTENT_TYPE, LLM_GATEWAY_API_KEY, LLM_GATEWAY_BASE_URL
from core.constants.constant import (
    KEY_AM_API_KEY,
    KEY_CHOICES,
    KEY_CONTENT,
    KEY_CONTENT_TYPE,
    KEY_DELTA,
    KEY_MESSAGE,
    KEY_MESSAGES,
    KEY_MODEL,
    KEY_STREAM,
    KEY_STREAM_DATA_PREFIX,
    KEY_TEMPERATURE,
)


class LLMGatewayClient(HttpClient):
    @classmethod
    def get_chat_completions(cls, messages, chat_model_name, temperature=1, **kwargs):
        """Given a list of messages, return the chat response from LLM Gateway with OpenAI schema models.

        Args:
            messages (list): A list of messages.
            chat_model_name (str): The name of the chat model.
            temperature (float, optional): The temperature of the chat model. Defaults to 1.
            **kwargs: Additional keyword arguments to be included in the context.

        Returns:
            list: A list of chat completions.
        """

        headers = {KEY_AM_API_KEY: LLM_GATEWAY_API_KEY, KEY_CONTENT_TYPE: JSON_CONTENT_TYPE}
        payload = {
            KEY_MODEL: chat_model_name,
            KEY_TEMPERATURE: temperature,
            KEY_MESSAGES: messages,
            **kwargs,
        }
        response = cls.sync_post(LLM_GATEWAY_BASE_URL, headers, payload)
        completions = []
        for result in response[KEY_CHOICES]:
            completions.append(result[KEY_MESSAGE])

        return completions

    @classmethod
    def get_chat_stream_completions(cls, messages, chat_model_name, temperature=1, **kwargs):
        """Given a list of messages, return the chat response from LLM Gateway with OpenAI schema models in stream mode.

        Args:
            messages (list): A list of messages.
            chat_model_name (str): The name of the chat model.
            temperature (float, optional): The temperature of the chat model. Defaults to 1.
            **kwargs: Additional keyword arguments to be included in the context.

        Yields:
            str: Incremental parts of the chat completion response.
        """

        headers = {KEY_AM_API_KEY: LLM_GATEWAY_API_KEY, KEY_CONTENT_TYPE: JSON_CONTENT_TYPE}
        payload = {
            KEY_MODEL: chat_model_name,
            KEY_TEMPERATURE: temperature,
            KEY_MESSAGES: messages,
            KEY_STREAM: True,
            **kwargs,
        }
        response = requests.post(LLM_GATEWAY_BASE_URL, headers=headers, json=payload, stream=True)
        for chunk in response.iter_lines():
            chunk = chunk.decode("utf-8")
            if chunk.startswith(KEY_STREAM_DATA_PREFIX):
                try:
                    chunk = json.loads(chunk.strip(KEY_STREAM_DATA_PREFIX))
                    content = chunk[KEY_CHOICES][0][KEY_DELTA][KEY_CONTENT]
                    if content is not None:
                        yield content
                except Exception:
                    continue
