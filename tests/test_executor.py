import pytest
from unittest.mock import patch, MagicMock
from src.executor.handler import execute_workflow

@patch('builtins.input')
@patch('src.executor.handler.run_in_sandbox')
@patch('builtins.print')
def test_execute_workflow_green(mock_print, mock_sandbox, mock_input):
    workflow = {"commands": ["ls", "pwd"]}
    risk_assessments = [
        {"risk_level": "green", "explanation": "Safe"},
        {"risk_level": "green", "explanation": "Safe"}
    ]

    mock_sandbox.return_value = ("output1", "", 0)

    execute_workflow(workflow, risk_assessments, mode='experimental')

    assert mock_sandbox.call_count == 2
    mock_sandbox.assert_any_call("ls", 'experimental')
    mock_sandbox.assert_any_call("pwd", 'experimental')

@patch('builtins.input')
@patch('src.executor.handler.run_in_sandbox')
@patch('builtins.print')
def test_execute_workflow_yellow_approved(mock_print, mock_sandbox, mock_input):
    workflow = {"commands": ["sudo apt update"]}
    risk_assessments = [{"risk_level": "yellow", "explanation": "Needs approval"}]

    mock_input.return_value = "y"
    mock_sandbox.return_value = ("Updated", "", 0)

    execute_workflow(workflow, risk_assessments, mode='conservative')

    mock_input.assert_called_once_with("Approve this command? (y/n): ")
    mock_sandbox.assert_called_once_with("sudo apt update", 'conservative')

@patch('builtins.input')
@patch('src.executor.handler.run_in_sandbox')
@patch('builtins.print')
def test_execute_workflow_yellow_denied(mock_print, mock_sandbox, mock_input):
    workflow = {"commands": ["dangerous cmd"]}
    risk_assessments = [{"risk_level": "yellow", "explanation": "Risky"}]

    mock_input.return_value = "n"

    execute_workflow(workflow, risk_assessments)

    mock_input.assert_called_once()
    mock_sandbox.assert_not_called()

@patch('builtins.input')
@patch('src.executor.handler.run_in_sandbox')
@patch('builtins.print')
def test_execute_workflow_red_blocked(mock_print, mock_sandbox, mock_input):
    workflow = {"commands": ["rm -rf /"]}
    risk_assessments = [{"risk_level": "red", "explanation": "Dangerous"}]

    execute_workflow(workflow, risk_assessments)

    mock_sandbox.assert_not_called()
    mock_input.assert_not_called()

@patch('builtins.input')
@patch('src.executor.handler.run_in_sandbox')
@patch('builtins.print')
def test_execute_workflow_mixed(mock_print, mock_sandbox, mock_input):
    workflow = {"commands": ["ls", "sudo cmd", "rm -rf /"]}
    risk_assessments = [
        {"risk_level": "green", "explanation": "Safe"},
        {"risk_level": "yellow", "explanation": "Needs approval"},
        {"risk_level": "red", "explanation": "Blocked"}
    ]

    mock_input.return_value = "y"
    mock_sandbox.return_value = ("output", "", 0)

    execute_workflow(workflow, risk_assessments, mode='hybrid')

    # Should call sandbox for first and second commands, but not third
    assert mock_sandbox.call_count == 2
    mock_input.assert_called_once()