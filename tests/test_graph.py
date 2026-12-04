from langchain_core.messages import AIMessage
from langchain_core.tools import tool

from app.agent.graph import GIVE_UP, TOOL_ERROR, build_agent


@tool
def list_slots() -> list[str]:
    """List the free slots."""
    return ["mon-0900"]


@tool("list_slots")
def broken_list_slots() -> list[str]:
    """List the free slots."""
    raise RuntimeError("db down at secret-host")


class FakeModel:
    """Asks for a tool `tool_turns` times, then answers 'done'."""

    def __init__(self, tool_turns):
        self.tool_turns = tool_turns
        self.calls = 0

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        self.calls += 1
        if self.calls <= self.tool_turns:
            call = {"name": "list_slots", "args": {}, "id": f"call-{self.calls}"}
            return AIMessage(content="", tool_calls=[call])
        return AIMessage(content="done")


def run(model, tools):
    agent = build_agent(model, tools)
    return agent.invoke({"messages": [("user", "hi")]}, config={"recursion_limit": 10})["messages"]


def test_no_tool_call_ends_after_one_model_call():
    model = FakeModel(tool_turns=0)
    assert run(model, [list_slots])[-1].content == "done"
    assert model.calls == 1


def test_tool_runs_then_model_answers():
    model = FakeModel(tool_turns=1)
    messages = run(model, [list_slots])
    assert "mon-0900" in messages[-2].content
    assert messages[-1].content == "done"


def test_endless_tool_loop_gives_up():
    model = FakeModel(tool_turns=99)
    messages = run(model, [list_slots])
    assert messages[-1].content == GIVE_UP
    assert model.calls == 4
    assert sum(1 for m in messages if m.type == "tool") == 3


def test_tool_crash_hides_server_details():
    messages = run(FakeModel(tool_turns=1), [broken_list_slots])
    assert messages[-2].content == TOOL_ERROR
    assert all("secret-host" not in str(m.content) for m in messages)
