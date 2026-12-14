
from typing import TypedDict, Any


class AgentState(TypedDict, total=False):

    # User input
    user_instruction: str

    # Planning
    execution_plan: list[str]
    current_step: int

    # Browser information
    current_url: str
    page_title: str
    dom_snapshot: dict[str, Any]

    # Agent decision
    next_action: dict[str, Any]

    # Execution
    action_result: str
    execution_history: list[dict[str, Any]]

    # Control
    status: str
    iteration: int
    error: str

    # Final response
    final_result: str
