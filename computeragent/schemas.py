from typing import Any, Literal, TypedDict

from pydantic import BaseModel, Field, model_validator

ActionType = Literal[
    "open_url",
    "get_dom_snapshot",
    "click_element",
    "fill_input",
    "press_key",
    "verify_navigation",
    "verify_text",
    "finish",
]

AgentStatus = Literal[
    "started",
    "planning",
    "observing",
    "executing",
    "verifying",
    "waiting_for_approval",
    "completed",
    "failed",
]

_REQUIRED_FIELDS_BY_ACTION: dict[str, tuple[str, ...]] = {
    "open_url": ("url",),
    "click_element": ("element_id",),
    "fill_input": ("element_id", "value"),
    "press_key": ("element_id", "key"),
    "verify_text": ("expected_text",),
}


class BrowserAction(BaseModel):
    """Structured representation of a single browser automation action."""

    action: ActionType
    url: str | None = None
    element_id: str | None = None
    value: str | None = None
    key: str | None = None
    expected_text: str | None = None
    reasoning: str | None = None

    @model_validator(mode="after")
    def validate_required_fields(self) -> "BrowserAction":
        required_fields = _REQUIRED_FIELDS_BY_ACTION.get(self.action, ())
        missing = []
        for field_name in required_fields:
            field_val = getattr(self, field_name)
            if field_val is None or (field_name != "value" and not field_val.strip()):
                missing.append(field_name)

        if missing:
            fields_str = ", ".join(missing)
            raise ValueError(
                f"Action '{self.action}' requires non-empty field(s): {fields_str}"
            )
        return self


class PlanStep(BaseModel):
    """A single step in an execution plan."""

    description: str
    expected_outcome: str
    requires_approval: bool = False


class ExecutionPlan(BaseModel):
    """Structured execution plan for completing a user instruction."""

    goal: str
    steps: list[PlanStep] = Field(..., min_length=1)
    success_criteria: str


class AgentState(TypedDict, total=False):
    """Shared state passed between LangGraph nodes."""

    user_instruction: str
    execution_plan: ExecutionPlan
    current_step: int
    current_url: str
    page_title: str
    dom_snapshot: dict[str, Any]
    next_action: BrowserAction
    action_result: dict[str, Any] | str
    execution_history: list[dict[str, Any]]
    status: AgentStatus
    iteration: int
    error: str | None
    final_result: str
