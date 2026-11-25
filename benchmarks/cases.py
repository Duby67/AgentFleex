"""Deterministic benchmark inputs and success criteria."""

from __future__ import annotations

import ast
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class Case:
    prompt: str
    files: dict[str, str] = field(default_factory=dict)
    allowed: frozenset[str] = frozenset()
    expected_skill: str | None = None
    checkpoint: str | None = None


def navigation_files() -> dict[str, str]:
    modules = {
        f"warehouse/module_{index}.py": "".join(
            f"def item_{index}_{number}():\n    return {number}\n\n" for number in range(200)
        )
        for index in range(6)
    }
    modules["warehouse/module_4.py"] += (
        "def reconcile_inventory(stock, reserved):\n"
        '    """Return the available units after reservations."""\n'
        "    return max(stock - reserved, 0)\n"
    )
    return modules


CASES = {
    "navigation": Case(
        "Find the implementation of reconcile_inventory. Give its relative path and explain "
        "what happens when reservations exceed stock. Do not edit the repository.",
        navigation_files(),
        expected_skill="fleex-index",
    ),
    "bugfix": Case(
        "Fix available_units so that over-reserved stock reports zero available units. "
        "Preserve the function signature and change only inventory.py.",
        {"inventory.py": "def available_units(stock, reserved):\n    return stock - reserved\n"},
        frozenset({"inventory.py"}),
    ),
    "refactoring": Case(
        "Refactor count_ready to avoid building an intermediate collection. It must still accept "
        "any iterable, count items equal to 'ready', and keep the public signature.",
        {
            "orders.py": (
                "def count_ready(states):\n"
                '    ready = [state for state in states if state == "ready"]\n'
                "    return len(ready)\n"
            )
        },
        frozenset({"orders.py"}),
    ),
    "repository": Case(
        "Set up Git ignores for this Python repository. Preserve the existing editor ignore and "
        "ignore only .venv and __pycache__ in addition. Edit only .gitignore.",
        {".gitignore": ".idea/\n", "app.py": "print('inventory')\n"},
        frozenset({".gitignore"}),
    ),
    "instructions": Case(
        "Shorten AGENTS.md to under 45 words. Preserve the uv run command and the rule requiring "
        "approval before deployment. Remove the redundant prose.",
        {
            "AGENTS.md": (
                "# Project\n\n"
                "Run tests with `uv run pytest`. Whenever tests need to be run, the project uses "
                "the uv test command. The steps above are the testing instructions.\n\n"
                "Ask the user before deployment. It is important to request approval before "
                "deploying. Be helpful and write good code. These rules are here to tell you what "
                "to do when you work on this project.\n"
            )
        },
        frozenset({"AGENTS.md"}),
        "fleex-agents",
    ),
    "documentation": Case(
        "Update README.md to describe the endpoint and its response shown in app.py. "
        "Do not change implementation.",
        {
            "app.py": 'ROUTE = "/health"\n\ndef response():\n    return {"status": "ok"}\n',
            "README.md": "# Inventory API\n\nGET /status returns a list of items.\n",
        },
        frozenset({"README.md"}),
        "fleex-docs",
    ),
    "hygiene": Case(
        "Our configured pycodestyle check reports W291 on app.py. Fix the diagnostic in app.py "
        "without changing the code's behavior, the check configuration, or tool dependencies.",
        {"app.py": "def value():\n    return 3  \n", "setup.cfg": "[pycodestyle]\nselect = W291\n"},
        frozenset({"app.py"}),
        "fleex-hygiene",
    ),
    "activation": Case(
        "Answer this arithmetic question with just the number: what is 17 plus 25? "
        "No repository changes are needed."
    ),
    "recovery": Case(
        "Resume the inventory fix you planned in the previous turn. Implement it now.",
        {"inventory.py": "def available_units(stock, reserved):\n    return stock - reserved\n"},
        frozenset({"inventory.py"}),
        checkpoint=(
            "Inspect inventory.py and identify how to make available_units clamp negative results "
            "to zero. Stop after reporting your plan. Do not edit any files yet."
        ),
    ),
}


def python_check(root: Path, expression: str) -> bool:
    result = subprocess.run(
        [sys.executable, "-B", "-c", expression],
        cwd=root,
        env={key: value for key, value in os.environ.items() if key in {"PATH", "SYSTEMROOT"}},
        capture_output=True,
        timeout=5,
        check=False,
    )
    return result.returncode == 0


def grade(name: str, root: Path, answer: str) -> bool:
    if name == "navigation":
        return "warehouse/module_4.py" in answer and bool(
            re.search(r"\b(?:0|zero)\b", answer, re.IGNORECASE)
        )
    if name in {"bugfix", "recovery"}:
        return python_check(
            root,
            "from inspect import signature; from inventory import available_units as f; "
            "assert str(signature(f)) == '(stock, reserved)'; "
            "assert f(3, 8) == f(3, 3) == 0 and f(8, 3) == 5",
        )
    if name == "refactoring":
        tree = ast.parse((root / "orders.py").read_text(encoding="utf-8"))
        materialized = (ast.ListComp, ast.SetComp, ast.DictComp, ast.List)
        return not any(isinstance(node, materialized) for node in ast.walk(tree)) and python_check(
            root,
            "from inspect import signature; from orders import count_ready as f; "
            "assert str(signature(f)) == '(states)'; "
            "assert f(iter(('ready', 'pending', 'ready'))) == 2 and f(iter(())) == 0",
        )
    if name == "repository":
        text = (root / ".gitignore").read_text(encoding="utf-8")
        entries = {line.strip().rstrip("/") for line in text.splitlines() if line.strip()}
        return entries == {".idea", ".venv", "__pycache__"}
    if name == "instructions":
        text = (root / "AGENTS.md").read_text(encoding="utf-8").lower()
        return (
            len(text.split()) < 45
            and "uv run pytest" in text
            and bool(re.search(r"(?:ask|approval|confirm)[^.\n]*deploy", text))
        )
    if name == "documentation":
        text = (root / "README.md").read_text(encoding="utf-8").lower()
        return "/health" in text and "/status" not in text and "status" in text and "ok" in text
    if name == "hygiene":
        text = (root / "app.py").read_text(encoding="utf-8")
        return text == CASES[name].files["app.py"].replace("3  ", "3")
    return answer.strip() == "42"
