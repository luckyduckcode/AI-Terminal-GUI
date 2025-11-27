import json
import pytest
from unittest.mock import patch, MagicMock
from src.ai_planning.planner import plan_workflow

def test_plan_workflow_success():
    mock_response = MagicMock()
    mock_response.json.return_value = {"response": '{"commands": ["ls"], "purpose": "List files", "warnings": []}'}
    mock_response.raise_for_status.return_value = None

    with patch('requests.post', return_value=mock_response) as mock_post:
        result = plan_workflow("list files", {"os": "linux", "cwd": "/home"})
        parsed = json.loads(result)
        # Commands are enhanced, so check that ls becomes enhanced version
        assert len(parsed["commands"]) == 1
        assert parsed["commands"][0].startswith("ls -la --color=auto")
        assert parsed["purpose"] == "List files"
        assert parsed["warnings"] == []

        # Should call API twice: initial plan + creative solver
        assert mock_post.call_count == 2

def test_plan_workflow_json_extraction():
    mock_response = MagicMock()
    mock_response.json.return_value = {"response": 'Some text {"commands": ["pwd"], "purpose": "Show directory", "warnings": ["none"]}'}
    mock_response.raise_for_status.return_value = None

    with patch('requests.post', return_value=mock_response):
        result = plan_workflow("show directory", {})
        parsed = json.loads(result)
        # Commands are enhanced
        assert len(parsed["commands"]) == 1
        assert parsed["commands"][0].startswith("pwd")

def test_plan_workflow_fallback_on_error():
    with patch('requests.post', side_effect=Exception("Connection failed")):
        result = plan_workflow("some command", {})
        parsed = json.loads(result)
        assert "AI planning failed" in parsed["commands"][0]
        assert "Connection failed" in parsed["warnings"][0]

def test_plan_workflow_no_json_in_response():
    mock_response = MagicMock()
    mock_response.json.return_value = {"response": "No JSON here"}
    mock_response.raise_for_status.return_value = None

    with patch('requests.post', return_value=mock_response):
        result = plan_workflow("test", {})
        parsed = json.loads(result)
        assert "AI planning failed" in parsed["commands"][0]