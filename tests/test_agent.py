import inspect
import json

from nuzlocke.agent import TOOL_FUNCTIONS, TOOLS, run_tool


def test_tool_schemas_match_function_signatures():
    for tool in TOOLS:
        spec = tool["function"]
        function = TOOL_FUNCTIONS[spec["name"]]
        expected = set(inspect.signature(function).parameters)
        declared = set(spec["parameters"]["properties"])
        assert declared == expected, spec["name"]


def test_run_tool_get_trainer():
    result = json.loads(run_tool("get_trainer", {"name": "roxanne"}))
    assert result["name"] == "Roxanne"


def test_run_tool_unknown_tool_returns_error():
    assert "error" in json.loads(run_tool("nao_existe", {}))


def test_run_tool_wrong_arguments_returns_error():
    assert "error" in json.loads(run_tool("get_trainer", {}))