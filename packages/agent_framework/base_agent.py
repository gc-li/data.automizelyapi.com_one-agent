"""BaseAgent — common boilerplate for all Sub Agent implementations.

Encapsulates AIGC stub URL construction, CustomGemini instantiation,
and create_agent + create_adk_agent calls so Sub Agents only need to
provide agent-specific config.
"""
from google.adk.agents.llm_agent import LlmAgent
from google.adk.agents.readonly_context import ReadonlyContext

from agent_framework.handlers.agent_factory import create_agent
from agent_framework.models.custom_gemini import CustomGemini
from agent_framework.services.chat_service import create_adk_agent
from core.configs.config import DIFF_ENV_CONFIG, LLM_GATEWAY_API_KEY
from core.constants.constant import MODEL_GEMINI_2_5_FLASH, VENDOR_VERTEX_AI


class BaseAgent:
    """Base class for all Sub Agents. Encapsulates common assembly boilerplate.

    Subclasses MUST override:
      - name: str              (agent name, e.g., "feed_copilot_agent")
      - tools: list            (ADK tool functions)
      - get_instruction() -> str  (base instruction text)

    Subclasses MAY override:
      - model_name: str        (default: MODEL_GEMINI_2_5_FLASH)
      - vendor: str            (default: VENDOR_VERTEX_AI)
      - before_model_callback: list  (default: [])
      - plugins: list          (default: [])
      - dynamic_instructions(ctx) -> str  (default: returns get_instruction())
    """

    # Class-level defaults — subclasses override as needed
    name: str = ""
    model_name: str = MODEL_GEMINI_2_5_FLASH
    vendor: str = VENDOR_VERTEX_AI
    tools: list = []
    before_model_callback: list = []
    plugins: list = []

    def __init__(self):
        """Initialize BaseAgent: build AIGC stub URL from DIFF_ENV_CONFIG and vendor."""
        aigc_domain = DIFF_ENV_CONFIG["aigc"]["domain"]
        self._aigc_stub_url = "{}/v1/stub/vendors/{}".format(aigc_domain, self.vendor)

    def get_instruction(self) -> str:
        """Return the base instruction text for this agent.

        Subclasses MUST override this method.

        Raises:
            NotImplementedError: Always — subclasses must provide instructions.
        """
        raise NotImplementedError("Subclasses must implement get_instruction()")

    def dynamic_instructions(self, ctx: ReadonlyContext) -> str:
        """Generate dynamic instructions for this agent given the request context.

        Default implementation returns get_instruction() unchanged.
        Subclasses may override to inject per-request context (e.g., user resource data).

        Args:
            ctx: Readonly context from the AG-UI ADK runtime.

        Returns:
            str: Final instruction string for this agent run.
        """
        return self.get_instruction()

    def _build_model(self) -> CustomGemini:
        """Create a CustomGemini instance configured for this agent.

        Returns:
            CustomGemini: Configured model adapter for LLM Gateway proxy.
        """
        return CustomGemini(
            model=self.model_name,
            base_url=self._aigc_stub_url,
            api_key=LLM_GATEWAY_API_KEY,
        )

    def build(self) -> tuple:
        """Assemble the LlmAgent and ADKAgent for this Sub Agent.

        Calls create_agent() then create_adk_agent() with all configured parameters.

        Returns:
            tuple[LlmAgent, ADKAgent]: (root_agent, adk_agent) ready to serve requests.
        """
        model = self._build_model()
        root_agent = create_agent(
            name=self.name,
            model=model,
            tools=self.tools,
            instruction_fn=self.dynamic_instructions,
            before_model_callback=self.before_model_callback,
            plugins=self.plugins,
        )
        adk_agent = create_adk_agent(root_agent, self.name)
        return root_agent, adk_agent
