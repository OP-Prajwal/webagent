from pydantic import ValidationError

from schemas import BrowserAction, ExecutionPlan, PlanStep


def run_tests() -> bool:
    results: list[tuple[str, bool, str]] = []

    def record(name: str, passed: bool, detail: str = "") -> None:
        results.append((name, passed, detail))

    # 1. Valid open_url action
    try:
        action = BrowserAction(
            action="open_url",
            url="https://example.com",
            reasoning="Navigate to target site",
        )
        record("1. Valid open_url action", action.url == "https://example.com")
    except Exception as exc:
        record("1. Valid open_url action", False, str(exc))

    # 2. Valid click_element action
    try:
        action = BrowserAction(action="click_element", element_id="el_1")
        record("2. Valid click_element action", action.element_id == "el_1")
    except Exception as exc:
        record("2. Valid click_element action", False, str(exc))

    # 3. Valid fill_input action
    try:
        action = BrowserAction(
            action="fill_input", element_id="el_2", value="wireless mouse"
        )
        record(
            "3. Valid fill_input action",
            action.element_id == "el_2" and action.value == "wireless mouse",
        )
    except Exception as exc:
        record("3. Valid fill_input action", False, str(exc))

    # 4. Valid press_key action
    try:
        action = BrowserAction(action="press_key", element_id="el_2", key="Enter")
        record(
            "4. Valid press_key action",
            action.element_id == "el_2" and action.key == "Enter",
        )
    except Exception as exc:
        record("4. Valid press_key action", False, str(exc))

    # 5. Valid verify_text action
    try:
        action = BrowserAction(action="verify_text", expected_text="Search results")
        record(
            "5. Valid verify_text action", action.expected_text == "Search results"
        )
    except Exception as exc:
        record("5. Valid verify_text action", False, str(exc))

    # 6. Invalid fill_input without a value
    try:
        BrowserAction(action="fill_input", element_id="el_2")
        record(
            "6. Invalid fill_input without a value",
            False,
            "Expected ValidationError was not raised",
        )
    except ValidationError:
        record("6. Invalid fill_input without a value", True)
    except Exception as exc:
        record("6. Invalid fill_input without a value", False, str(exc))

    # 7. Invalid click_element without an element ID
    try:
        BrowserAction(action="click_element")
        record(
            "7. Invalid click_element without an element ID",
            False,
            "Expected ValidationError was not raised",
        )
    except ValidationError:
        record("7. Invalid click_element without an element ID", True)
    except Exception as exc:
        record("7. Invalid click_element without an element ID", False, str(exc))

    # 8. Valid execution plan
    valid_plan = None
    try:
        valid_plan = ExecutionPlan(
            goal="Search for wireless mouse",
            steps=[
                PlanStep(
                    description="Open Amazon",
                    expected_outcome="Amazon homepage loads",
                ),
                PlanStep(
                    description="Search for wireless mouse",
                    expected_outcome="Search results are displayed",
                    requires_approval=False,
                ),
            ],
            success_criteria="At least three wireless mouse products are visible",
        )
        record("8. Valid execution plan", len(valid_plan.steps) == 2)
    except Exception as exc:
        record("8. Valid execution plan", False, str(exc))

    # 9. Invalid execution plan with empty steps
    try:
        ExecutionPlan(
            goal="Empty plan",
            steps=[],
            success_criteria="None",
        )
        record(
            "9. Invalid execution plan with empty steps",
            False,
            "Expected ValidationError was not raised",
        )
    except ValidationError:
        record("9. Invalid execution plan with empty steps", True)
    except Exception as exc:
        record("9. Invalid execution plan with empty steps", False, str(exc))

    # 10. Serialization using model_dump()
    dumped = None
    try:
        assert valid_plan is not None
        dumped = valid_plan.model_dump()
        ok = (
            isinstance(dumped, dict)
            and dumped.get("goal") == "Search for wireless mouse"
            and len(dumped.get("steps", [])) == 2
        )
        record("10. Serialization using model_dump()", ok)
    except Exception as exc:
        record("10. Serialization using model_dump()", False, str(exc))

    # 11. Deserialization using model_validate()
    try:
        assert dumped is not None
        restored = ExecutionPlan.model_validate(dumped)
        ok = restored == valid_plan
        record("11. Deserialization using model_validate()", ok)
    except Exception as exc:
        record("11. Deserialization using model_validate()", False, str(exc))

    print("\nSchema Validation Test Results")
    print("=" * 50)
    all_passed = True
    for name, passed, detail in results:
        status = "PASS" if passed else "FAIL"
        if not passed:
            all_passed = False
        suffix = f" ({detail})" if detail else ""
        print(f"[{status}] {name}{suffix}")
    print("=" * 50)
    print(f"Summary: {sum(1 for _, p, _ in results if p)}/{len(results)} passed")
    return all_passed


if __name__ == "__main__":
    success = run_tests()
    raise SystemExit(0 if success else 1)
