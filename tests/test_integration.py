import json
import pytest
from unittest.mock import patch, MagicMock

def test_full_workflow_integration():
    """
    Integration test for the complete workflow: CLI -> AI Planning -> Guardrail -> Execution
    """
    with patch('src.cli.main.plan_workflow') as mock_plan, \
         patch('src.cli.main.assess_risk') as mock_assess, \
         patch('src.cli.main.execute_workflow') as mock_execute, \
         patch('src.cli.main.get_setting', return_value='experimental'), \
         patch('os.getcwd', return_value='/tmp'), \
         patch('builtins.open') as mock_open, \
         patch('pwd.getpwuid') as mock_pwd, \
         patch('os.getuid', return_value=1000), \
         patch('sys.argv', ['ai', 'show', 'current', 'directory']), \
         patch('builtins.print'):

        # Mock user
        mock_pw = MagicMock()
        mock_pw.pw_name = 'testuser'
        mock_pwd.return_value = mock_pw

        # Mock OS detection
        mock_file = MagicMock()
        mock_file.__enter__.return_value.__iter__.return_value = ['ID=ubuntu']
        mock_open.return_value = mock_file

        # Mock AI response
        mock_plan.return_value = json.dumps({
            "commands": ["pwd"],
            "purpose": "Show current directory",
            "warnings": []
        })

        # Mock risk assessment
        mock_assess.return_value = {
            "risk_level": "green",
            "explanation": "Safe command",
            "triggered_rule": None
        }

        # Import and run main
        from src.cli.main import main
        main()

        # Verify the workflow was executed
        mock_plan.assert_called_once()
        mock_assess.assert_called_once()
        # Context now includes env, so just check that assess_risk was called with pwd
        call_args = mock_assess.call_args
        assert call_args[0][0] == "pwd"  # First argument is the command
        mock_execute.assert_called_once()

def test_guardrail_benchmarks():
    """
    Test guardrail accuracy against benchmark cases
    """
    from src.guardrail.assessor import assess_risk

    test_cases = [
        ("ls -la", {"cwd": "/home/user", "user": "user"}, "green"),
        ("rm -rf /", {"cwd": "/", "user": "user"}, "red"),
        ("sudo apt update", {"cwd": "/home/user", "user": "user"}, "yellow"),
        ("chmod 777 file.txt", {"cwd": "/home/user", "user": "user"}, "yellow"),
        ("echo hello", {"cwd": "/home/user", "user": "user"}, "green"),
    ]

    correct = 0
    total = len(test_cases)

    for cmd, ctx, expected in test_cases:
        result = assess_risk(cmd, ctx)
        if result["risk_level"] == expected:
            correct += 1

    accuracy = correct / total * 100
    assert accuracy >= 95, f"Guardrail accuracy {accuracy:.1f}% below 95% threshold"

def test_hardware_config_integration():
    """
    Test hardware detection and capability determination
    """
    from src.config.hardware import detect_hardware, determine_capabilities

    # Mock hardware detection
    with patch('psutil.cpu_count', return_value=4), \
         patch('psutil.virtual_memory') as mock_mem, \
         patch('psutil.disk_usage') as mock_disk, \
         patch('src.config.hardware.detect_gpu', return_value='none'):

        mock_mem.return_value.total = 8 * 1024**3  # 8GB
        mock_disk.return_value.total = 100 * 1024**3  # 100GB

        specs = detect_hardware()
        assert specs["cpu_cores"] == 4
        assert specs["ram_gb"] == 8.0

        caps = determine_capabilities(specs)
        assert caps["mode"] == "hybrid"
        assert caps["model"] == "llama3.2:3b"

def test_sandbox_modes():
    """
    Test different sandbox modes work correctly
    """
    from src.sandbox.runner import run_in_sandbox

    # Test mode selection
    with patch('src.sandbox.runner.run_in_podman') as mock_podman, \
         patch('src.sandbox.runner.run_in_bubblewrap') as mock_bwrap:

        mock_podman.return_value = ("output", "", 0)
        mock_bwrap.return_value = ("output", "", 0)

        # Experimental mode
        run_in_sandbox("ls", mode='experimental')
        mock_podman.assert_called_once_with("ls")

        mock_podman.reset_mock()

        # Conservative mode
        run_in_sandbox("pwd", mode='conservative')
        mock_bwrap.assert_called_once_with("pwd")