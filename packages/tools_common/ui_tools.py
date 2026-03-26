"""UI tools - follow-up question display for ADK agents."""
import json

from google.adk.tools.tool_context import ToolContext


def display_followup_questions(suggestions: list[dict], tool_context: ToolContext) -> str:
    """Display follow-up question suggestions as clickable buttons to guide the conversation.

    - This tool renders questions as clickable UI buttons - DO NOT repeat them as text
    - Call this tool at the end of your response to reduce typing burden for users
    - The tool handles all UI rendering automatically

    Args:
        suggestions (list[dict]): A list of 2-3 suggested follow-up questions. Each suggestion
            must be a dictionary with the following structure:
            {
                "display": str,  # Short, actionable text for the UI button (keep under 20 characters)
                "query": str,     # Complete question that will be sent when the user clicks
                "direct_send": bool  # If True, the question will be sent immediately upon click without
                    further modification by the user on the question or any placeholders
            }

    Important Notes:
        - **Only suggest questions within your defined capabilities**
        - Do NOT suggest questions about features you cannot handle
        - Use the same language as the user's input (default to English if unclear)
        - Make suggestions specific to current conversation context, avoid generic questions
        - Keep 'display' text concise, make 'query' text complete and contextual
        - The 'direct_send' field should be used judiciously; only set it to True for questions that
            can be answered without any additional user input or modification.

    Example:
        suggestions=[
            {
                "display": "Check Listing Status",
                "query": "Show me the current status of my product listings and highlight any that need attention",
                "direct_send": True
            },
            {
                "display": "Fix Unready Items",
                "query": "Help me identify and fix validation errors for listings that aren't ready to publish",
                "direct_send": True
            },
            {
                "display": "Search Products by Tag",
                "query": "Find products with the 'bestseller' tag and show their listing status",
                "direct_send": False
            }
        ]

    Returns:
        str: JSON string confirming the display of follow-up questions.
    """

    if len(suggestions) > 3:
        suggestions = suggestions[:3]
    for suggestion in suggestions:
        if suggestion.get("direct_send") is None:
            suggestion["direct_send"] = False
    result = {
        "message": "The follow-up questions have been displayed to the user.",
        "followup_questions": suggestions,
    }
    tool_context.actions.skip_summarization = True

    return json.dumps(result, ensure_ascii=False)
