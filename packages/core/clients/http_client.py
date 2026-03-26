"""
@Author: k.liang
@File: http_client.py
@Time: 2023/10/08
@Desc: HTTP 连接器
"""
import asyncio
from time import sleep

import httpx
import newrelic.agent

from core.configs.config import DEFAULT_REQUEST_TIMEOUT, DEFAULT_RETRY, DEFAULT_RETRY_TIME


class HttpClient:
    @classmethod
    @newrelic.agent.function_trace()
    async def async_post(cls, url, headers, payload, timeout=DEFAULT_REQUEST_TIMEOUT, retry=DEFAULT_RETRY):
        """Asynchronous http post request.

        Args:
            url (str): Http url in request.
            headers (dict): Http headers in request.
            payload (dict): Http payload in request.
            timeout (int, optional): Request timeout. Defaults to `DEFAULT_REQUEST_TIMEOUT`.
            retry (int, optional): Number of Request retries. Defaults to `DEFAULT_RETRY`.

        Returns:
            dict: The response from the http request.

        Raises:
            RequestError: An error occurred when sending http request.
        """

        messages = []
        async with httpx.AsyncClient() as client:
            for _ in range(retry):
                try:
                    resp = await client.post(url, headers=headers, json=payload, timeout=timeout)
                    if resp.status_code in (200, 201):
                        output = resp.json()
                        return output
                    else:
                        messages.append(
                            f"Failed to request url {url} with status {resp.status_code}, content: {resp.content}"
                        )
                        await asyncio.sleep(DEFAULT_RETRY_TIME)
                except Exception as e:
                    messages.append(f"Failed to request url {url} with the following exception: {repr(e)}")
                    await asyncio.sleep(DEFAULT_RETRY_TIME)
            raise httpx.RequestError(
                f"Failed to request url {url} after {retry} retries, with messages {messages}"
            )

    @classmethod
    @newrelic.agent.function_trace()
    def sync_post(cls, url, headers, payload, timeout=DEFAULT_REQUEST_TIMEOUT, retry=DEFAULT_RETRY):
        """Synchronous http post request.

        Args:
            url (str): Http url in request.
            headers (dict): Http headers in request.
            payload (dict): Http payload in request.
            timeout (int, optional): Request timeout. Defaults to `DEFAULT_REQUEST_TIMEOUT`.
            retry (int, optional): Number of Request retries. Defaults to `DEFAULT_RETRY`.

        Returns:
            dict: The response from the http request.

        Raises:
            RequestError: An error occurred when sending http request.
        """

        messages = []
        for _ in range(retry):
            try:
                resp = httpx.post(url, headers=headers, json=payload, timeout=timeout)
                if resp.status_code in (200, 201):
                    output = resp.json()
                    return output
                else:
                    messages.append(
                        f"Failed to request url {url} with status {resp.status_code}, content: {resp.content}"
                    )
                    sleep(DEFAULT_RETRY_TIME)
            except Exception as e:
                messages.append(f"Failed to request url {url} with the following exception: {repr(e)}")
                sleep(DEFAULT_RETRY_TIME)
        raise httpx.RequestError(
            f"Failed to request url {url} after {retry} retries, with error messages {messages}"
        )

    @classmethod
    @newrelic.agent.function_trace()
    async def async_get(cls, url, headers, params=None, timeout=DEFAULT_REQUEST_TIMEOUT, retry=DEFAULT_RETRY):
        """Asynchronous http get request.

        Args:
            url (str): Http url in request.
            headers (dict): Http headers in request.
            params (dict, optional): Query parameters in request. Defaults to None.
            timeout (int, optional): Request timeout. Defaults to `DEFAULT_REQUEST_TIMEOUT`.
            retry (int, optional): Number of Request retries. Defaults to `DEFAULT_RETRY`.

        Returns:
            dict: The response from the http request.

        Raises:
            RequestError: An error occurred when sending http request.
        """

        messages = []
        async with httpx.AsyncClient() as client:
            for _ in range(retry):
                try:
                    resp = await client.get(url, headers=headers, params=params, timeout=timeout)
                    if resp.status_code in (200, 201):
                        output = resp.json()
                        return output
                    else:
                        messages.append(
                            f"Failed to request url {url} with status {resp.status_code}, content: {resp.content}"
                        )
                        await asyncio.sleep(DEFAULT_RETRY_TIME)
                except Exception as e:
                    messages.append(f"Failed to request url {url} with the following exception: {repr(e)}")
                    await asyncio.sleep(DEFAULT_RETRY_TIME)
            raise httpx.RequestError(
                f"Failed to request url {url} after {retry} retries, with messages {messages}"
            )

    @classmethod
    @newrelic.agent.function_trace()
    def sync_get(cls, url, headers, params=None, timeout=DEFAULT_REQUEST_TIMEOUT, retry=DEFAULT_RETRY):
        """Synchronous http get request.

        Args:
            url (str): Http url in request.
            headers (dict): Http headers in request.
            params (dict, optional): Query parameters in request. Defaults to None.
            timeout (int, optional): Request timeout. Defaults to `DEFAULT_REQUEST_TIMEOUT`.
            retry (int, optional): Number of Request retries. Defaults to `DEFAULT_RETRY`.

        Returns:
            dict: The response from the http request.

        Raises:
            RequestError: An error occurred when sending http request.
        """

        messages = []
        for _ in range(retry):
            try:
                resp = httpx.get(url, headers=headers, params=params, timeout=timeout)
                if resp.status_code in (200, 201):
                    output = resp.json()
                    return output
                else:
                    messages.append(
                        f"Failed to request url {url} with status {resp.status_code}, content: {resp.content}"
                    )
                    sleep(DEFAULT_RETRY_TIME)
            except Exception as e:
                messages.append(f"Failed to request url {url} with the following exception: {repr(e)}")
                sleep(DEFAULT_RETRY_TIME)
        raise httpx.RequestError(
            f"Failed to request url {url} after {retry} retries, with error messages {messages}"
        )

    @classmethod
    @newrelic.agent.function_trace()
    def sync_put(cls, url, headers, payload, timeout=DEFAULT_REQUEST_TIMEOUT, retry=DEFAULT_RETRY):
        """Synchronous http put request.

        Args:
            url (str): Http url in request.
            headers (dict): Http headers in request.
            payload (dict): Http payload in request.
            timeout (int, optional): Request timeout. Defaults to `DEFAULT_REQUEST_TIMEOUT`.
            retry (int, optional): Number of Request retries. Defaults to `DEFAULT_RETRY`.

        Returns:
            dict: The response from the http request.

        Raises:
            RequestError: An error occurred when sending http request.
        """

        messages = []
        for _ in range(retry):
            try:
                resp = httpx.put(url, headers=headers, json=payload, timeout=timeout)
                if resp.status_code in (200, 201):
                    output = resp.json()
                    return output
                else:
                    messages.append(
                        f"Failed to request url {url} with status {resp.status_code}, content: {resp.content}"
                    )
                    sleep(DEFAULT_RETRY_TIME)
            except Exception as e:
                messages.append(f"Failed to request url {url} with the following exception: {repr(e)}")
                sleep(DEFAULT_RETRY_TIME)
        raise httpx.RequestError(
            f"Failed to request url {url} after {retry} retries, with error messages {messages}"
        )
