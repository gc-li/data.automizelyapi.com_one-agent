---
phase: quick-260327-fir
plan: 01
type: execute
wave: 1
depends_on: []
files_modified:
  - packages/agent_framework/base_agent.py
  - packages/agent_framework/__init__.py
  - apps/feed_copilot/agent.py
  - tests/packages/test_base_agent.py
autonomous: true
requirements: []
must_haves:
  truths:
    - "BaseAgent class encapsulates AIGC stub URL building, CustomGemini creation, create_agent(), and create_adk_agent() boilerplate"
    - "feed_copilot agent.py subclasses BaseAgent and removes all boilerplate, retaining only feed-copilot-specific config"
    - "Existing tests still pass — no regressions"
  artifacts:
    - path: "packages/agent_framework/base_agent.py"
      provides: "BaseAgent class"
      exports: ["BaseAgent"]
    - path: "apps/feed_copilot/agent.py"
      provides: "FeedCopilotAgent subclass"
    - path: "tests/packages/test_base_agent.py"
      provides: "Unit tests for BaseAgent"
  key_links:
    - from: "packages/agent_framework/base_agent.py"
      to: "packages/agent_framework/handlers/agent_factory.py"
      via: "create_agent() call in build()"
      pattern: "create_agent\\("
    - from: "packages/agent_framework/base_agent.py"
      to: "packages/agent_framework/services/chat_service.py"
      via: "create_adk_agent() call in build()"
      pattern: "create_adk_agent\\("
    - from: "apps/feed_copilot/agent.py"
      to: "packages/agent_framework/base_agent.py"
      via: "class inheritance"
      pattern: "class.*BaseAgent"
---

<objective>
Create a BaseAgent class in packages/agent_framework that encapsulates the common boilerplate for all sub-agents (AIGC stub URL construction, CustomGemini instantiation, create_agent + create_adk_agent calls). Refactor feed_copilot to subclass BaseAgent, removing duplicated setup code. This enables future sub-agents to inherit the same pattern with minimal config.

Purpose: Reduce boilerplate across sub-agents; establish a single inheritance point for agent assembly.
Output: BaseAgent class, refactored feed_copilot, unit tests.
</objective>

<execution_context>
@$HOME/.claude/get-shit-done/workflows/execute-plan.md
@$HOME/.claude/get-shit-done/templates/summary.md
</execution_context>

<context>
@packages/agent_framework/__init__.py
@packages/agent_framework/handlers/agent_factory.py
@packages/agent_framework/models/custom_gemini.py
@packages/agent_framework/services/chat_service.py
@apps/feed_copilot/agent.py
@apps/feed_copilot/configs/config.py
@apps/feed_copilot/configs/prompt.py
@core/configs/config.py (for DIFF_ENV_CONFIG, LLM_GATEWAY_API_KEY)
@core/constants/constant.py (for MODEL_*, VENDOR_*)
</context>

<interfaces>
<!-- Key types and contracts the executor needs -->

From packages/agent_framework/handlers/agent_factory.py:
```python
def create_agent(name, model, tools, instruction_fn, before_model_callback=None, plugins=None) -> LlmAgent
```

From packages/agent_framework/services/chat_service.py:
```python
def create_adk_agent(root_agent: LlmAgent, app_name: str) -> ADKAgent
```

From packages/agent_framework/models/custom_gemini.py:
```python
class CustomGemini(Gemini):
    def __init__(self, model: str, base_url: str, api_key: str, **kwargs)
```

From packages/core/configs/config.py:
```python
DIFF_ENV_CONFIG: dict  # env-keyed config dict
LLM_GATEWAY_API_KEY: str
```

From packages/core/constants/constant.py:
```python
VENDOR_VERTEX_AI = "VertexAI"
MODEL_GEMINI_2_5_FLASH = "gemini-2.5-flash"
```
</interfaces>

<tasks>

<task type="auto" tdd="true">
  <name>Task 1: Create BaseAgent class and unit tests</name>
  <files>packages/agent_framework/base_agent.py, packages/agent_framework/__init__.py, tests/packages/test_base_agent.py</files>
  <behavior>
    - Test 1: BaseAgent subclass with name/model_name/vendor/tools/instruction_fn overrides produces a valid root_agent (LlmAgent instance)
    - Test 2: BaseAgent subclass produces a valid adk_agent via build()
    - Test 3: AIGC stub URL is correctly assembled from DIFF_ENV_CONFIG["aigc"]["domain"] + vendor
    - Test 4: Default vendor is VENDOR_VERTEX_AI, default model is MODEL_GEMINI_2_5_FLASH
    - Test 5: before_model_callback and plugins are passed through to create_agent()
    - Test 6: Subclass can override dynamic_instructions() to inject context
  </behavior>
  <action>
Create `packages/agent_framework/base_agent.py` with a `BaseAgent` class:

```python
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
```

Key implementation details:
- `__init__(self)`: Build AIGC stub URL from `DIFF_ENV_CONFIG["aigc"]["domain"]` and `self.vendor`. Store as `self._aigc_stub_url`.
- `_build_model(self) -> CustomGemini`: Create CustomGemini with `self.model_name`, `self._aigc_stub_url`, `LLM_GATEWAY_API_KEY`.
- `build(self) -> tuple[LlmAgent, ADKAgent]`: Call `create_agent()` with all params, then `create_adk_agent()`. Return `(root_agent, adk_agent)`.
- `dynamic_instructions(self, ctx: ReadonlyContext) -> str`: Default implementation returns `self.get_instruction()`. Subclasses override to add context injection.
- The `instruction_fn` passed to `create_agent` should be a lambda/method that calls `self.dynamic_instructions(ctx)`.
- Use class-level attributes for `name`, `model_name`, `vendor`, `tools`, `before_model_callback`, `plugins` with sensible defaults.
- `get_instruction()` raises `NotImplementedError` by default (force subclasses to provide it).

Add `BaseAgent` to `packages/agent_framework/__init__.py` exports:
- Import: `from agent_framework.base_agent import BaseAgent`
- Add `"BaseAgent"` to `__all__`

Write tests in `tests/packages/test_base_agent.py`:
- Mock `DIFF_ENV_CONFIG` and `LLM_GATEWAY_API_KEY` from `core.configs.config`
- Mock `create_agent` and `create_adk_agent` to avoid real ADK initialization
- Test that build() calls create_agent with correct args
- Test URL assembly: `{domain}/v1/stub/vendors/{vendor}`
- Test that dynamic_instructions default calls get_instruction()
- Test that subclass override of dynamic_instructions is used
  </action>
  <verify>
    <automated>cd /Users/gc.li/Documents/data.automizelyapi.com_one-agent && python -m pytest tests/packages/test_base_agent.py -x -v 2>&1 | tail -30</automated>
  </verify>
  <done>BaseAgent class exists with build() method, exported from agent_framework, all unit tests pass</done>
</task>

<task type="auto">
  <name>Task 2: Refactor feed_copilot to subclass BaseAgent</name>
  <files>apps/feed_copilot/agent.py</files>
  <action>
Rewrite `apps/feed_copilot/agent.py` to subclass `BaseAgent`:

```python
class FeedCopilotAgent(BaseAgent):
    name = AGENT_NAME
    # model_name and vendor use defaults (MODEL_GEMINI_2_5_FLASH, VENDOR_VERTEX_AI)

    @property
    def tools(self):
        return [display_followup_questions, self._search_help_articles]

    @property
    def before_model_callback(self):
        return [detect_jailbreak]

    def __init__(self):
        # Create search tool with feed_copilot-specific Dify credentials
        self._search_help_articles = search_knowledge_base(
            workflow_url=DIFY_WORKFLOW_URL,
            workflow_key=DIFY_RAG_WORKFLOW_KEY,
            am_api_key=LLM_GATEWAY_API_KEY,
        )
        super().__init__()

    def get_instruction(self) -> str:
        return AGENT_INSTRUCTION

    def dynamic_instructions(self, ctx: ReadonlyContext) -> str:
        instructions = self.get_instruction()
        context_items = ctx.state.get(CONTEXT_STATE_KEY, [])
        if context_items:
            user_resource = parse_user_resource_from_context_items(context_items)
            user_resource_prompt = build_user_resource_prompt(user_resource)
            if user_resource_prompt:
                instructions += f"\n\n## User Context\n{user_resource_prompt}"
        return instructions
```

At module level (after class definition), instantiate and expose the same module-level variables that gateway.main and tests expect:

```python
_agent = FeedCopilotAgent()
root_agent, adk_agent = _agent.build()
```

This preserves backward compatibility: `from feed_copilot.agent import root_agent, adk_agent` still works.

Keep all existing imports that are still needed (ag_ui_adk, tools_common, feed_copilot.configs). Remove imports that are now handled by BaseAgent (create_agent, CustomGemini, create_adk_agent, DIFF_ENV_CONFIG directly for URL building, MODEL_GEMINI_2_5_FLASH, VENDOR_VERTEX_AI).

Note: LLM_GATEWAY_API_KEY is still needed for search_knowledge_base() call, so keep that import.
  </action>
  <verify>
    <automated>cd /Users/gc.li/Documents/data.automizelyapi.com_one-agent && python -m pytest tests/ -x -v 2>&1 | tail -40</automated>
  </verify>
  <done>feed_copilot/agent.py uses FeedCopilotAgent(BaseAgent), module-level root_agent and adk_agent still exported, all existing tests pass with no regressions</done>
</task>

</tasks>

<verification>
1. `python -m pytest tests/packages/test_base_agent.py -x -v` — BaseAgent unit tests pass
2. `python -m pytest tests/ -x -v` — All existing tests pass (no regressions)
3. `python -c "from agent_framework import BaseAgent; print(BaseAgent)"` — BaseAgent importable from package
4. `python -c "from feed_copilot.agent import root_agent, adk_agent; print(type(root_agent), type(adk_agent))"` — backward compat maintained
</verification>

<success_criteria>
- BaseAgent class in packages/agent_framework/base_agent.py with build() returning (root_agent, adk_agent)
- BaseAgent exported from agent_framework.__init__.py
- feed_copilot/agent.py uses class FeedCopilotAgent(BaseAgent) with no duplicated boilerplate
- Module-level root_agent and adk_agent still accessible for backward compatibility
- All tests pass including new test_base_agent.py
</success_criteria>

<output>
After completion, create `.planning/quick/260327-fir-packages-base-agent-agent-base-agent-fee/260327-fir-SUMMARY.md`
</output>
