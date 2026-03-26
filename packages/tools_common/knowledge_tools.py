"""Knowledge tools - RAG knowledge base retrieval for ADK agents."""
import json
from typing import Callable

from core.clients.http_client import HttpClient
from core.configs.config import JSON_CONTENT_TYPE
from core.constants.constant import (
    KEY_AM_API_KEY,
    KEY_AUTHORIZATION,
    KEY_BLOCKING,
    KEY_CONTENT_TYPE,
    KEY_DATA,
    KEY_INPUTS,
    KEY_METADATA,
    KEY_OUTPUTS,
    KEY_QUERY,
    KEY_RESPONSE_MODE,
    KEY_RESULTS,
    ROLE_USER,
)
from core.utils.context import get_user_id


def search_knowledge_base(workflow_url: str, workflow_key: str, am_api_key: str) -> Callable[[str], str]:
    """Create a RAG knowledge base search tool configured for a specific Sub Agent.

    Each Sub Agent has its own Dify workflow configuration. This factory returns
    a tool function pre-configured with those credentials.

    Args:
        workflow_url: The Dify workflow API URL.
        workflow_key: The Dify RAG workflow authorization key.
        am_api_key: The AM API key for authentication.

    Returns:
        A function (query: str) -> str suitable for ADK tool registration.
    """

    def _search(query: str) -> str:
        """Search help articles and knowledge base to answer user queries on features, usage, best practices, and troubleshooting.

        - You should always cite the source document name and URL in your response in the
            markdown format [document_name](url) so that the user can refer to the original article for more details.

        Args:
            query: The query string for RAG knowledge retrieval.

        Returns:
            JSON string of search results including document name, score, url, title, and content.
        """
        user_id = get_user_id()
        headers = {
            KEY_AM_API_KEY: am_api_key,
            KEY_CONTENT_TYPE: JSON_CONTENT_TYPE,
            KEY_AUTHORIZATION: "Bearer {}".format(workflow_key),
        }
        payload = {
            KEY_INPUTS: {KEY_QUERY: query},
            KEY_RESPONSE_MODE: KEY_BLOCKING,
            ROLE_USER: user_id,
        }
        try:
            response = HttpClient.sync_post(workflow_url, headers, payload)
            raw_results = response[KEY_DATA][KEY_OUTPUTS][KEY_RESULTS]
            results = []
            for res in raw_results:
                results.append(
                    {
                        "document_name": res[KEY_METADATA].get("document_name", ""),
                        "score": res[KEY_METADATA].get("score", ""),
                        "url": res[KEY_METADATA].get("url", ""),
                        "title": res.get("title", ""),
                        "content": res.get("content", ""),
                    }
                )
            return json.dumps(results)
        except Exception as e:
            return json.dumps({"error": str(e)})

    return _search
