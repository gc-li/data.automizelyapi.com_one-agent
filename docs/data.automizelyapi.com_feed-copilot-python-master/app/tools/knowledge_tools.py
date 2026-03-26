"""
@Author: k.liang
@File: knowledge_tools.py
@Time: 2025/12/10
@Desc: Knowledge tools - functions for knowledge retrieval
"""
import json

from clients.http_client import HttpClient
from configs.config import (
    AM_API_KEY,
    DIFY_RAG_WORKFLOW_KEY,
    DIFY_WORKFLOW_URL,
    JSON_CONTENT_TYPE,
)
from constants.constant import (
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
from utils.context import get_user_id


def search_help_articles(query: str) -> str:
    """Search AfterShip Feed help articles and TikTok Shop Academy knowledge base
        to answer user queries on feature, usage, best practices, and troubleshooting.

    - You should always cite the source document name and URL in your response in the
        markdown format [document_name](url) so that the user can refer to the original article for more details.

    Args:
        query (str): The query string for RAG knowledge retrieval.

    Returns:
        str: JSON string of search results including document name, score, url, title, and content.
    """

    user_id = get_user_id()
    headers = {
        KEY_AM_API_KEY: AM_API_KEY,
        KEY_CONTENT_TYPE: JSON_CONTENT_TYPE,
        KEY_AUTHORIZATION: "Bearer {}".format(DIFY_RAG_WORKFLOW_KEY),
    }
    payload = {
        KEY_INPUTS: {KEY_QUERY: query},
        KEY_RESPONSE_MODE: KEY_BLOCKING,
        ROLE_USER: user_id,
    }
    try:
        response = HttpClient.sync_post(DIFY_WORKFLOW_URL, headers, payload)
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
