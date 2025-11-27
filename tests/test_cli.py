import json
import pytest
from unittest.mock import patch, MagicMock
from src.cli.main import main

@patch('src.cli.main.execute_workflow')
@patch('src.cli.main.get_setting')
@patch('src.cli.main.assess_risk')
@patch('src.cli.main.plan_workflow')
@patch('os.getcwd')
@patch('builtins.open')
@patch('pwd.getpwuid')
@patch('os.getuid')
@patch('sys.argv', ['ai', 'list', 'files'])
@patch('builtins.print')
def test_main_full_flow(mock_print, mock_getuid, mock_getpwuid, mock_open, mock_getcwd,
                       mock_plan, mock_assess, mock_get_setting, mock_execute):
    # Mock context gathering
    mock_getcwd.return_value = "/home/user"
    mock_getuid.return_value = 1000
    mock_pw = MagicMock()
    mock_pw.pw_name = "testuser"
    mock_getpwuid.return_value = mock_pw

    mock_file = MagicMock()
    mock_file.__enter__.return_value.__iter__.return_value = ['ID=ubuntu']
    mock_open.return_value = mock_file

    # Mock AI planning
    mock_plan.return_value = '{"commands": ["ls", "pwd"], "purpose": "List files", "warnings": []}'

    # Mock risk assessment
    mock_assess.side_effect = [
        {"risk_level": "green", "explanation": "Safe"},
        {"risk_level": "green", "explanation": "Safe"}
    ]

    # Mock settings
    mock_get_setting.return_value = "hybrid"

    # Run main
    main()

    # Verify calls
    mock_plan.assert_called_once()
    args = mock_plan.call_args[0]
    assert args[0] == "list files"
    assert args[1]["cwd"] == "/home/user"
    assert args[1]["os"] == "ubuntu"
    assert args[1]["user"] == "testuser"

    assert mock_assess.call_count == 2
    mock_get_setting.assert_called_once_with("mode")

    mock_execute.assert_called_once()
    exec_args = mock_execute.call_args[0]
    workflow = exec_args[0]
    risks = exec_args[1]
    mode = exec_args[2]
    assert workflow["commands"] == ["ls", "pwd"]
    assert len(risks) == 2
    assert mode == "hybrid"

@patch('sys.argv', ['ai'])
@patch('builtins.print')
def test_main_no_args(mock_print, capsys):
    with pytest.raises(SystemExit):
        main()