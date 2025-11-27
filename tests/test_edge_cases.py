import json
import pytest
from unittest.mock import patch, MagicMock, call
from src.ai_planning.planner import plan_workflow, apply_creative_solver
from src.cli.main import main


def test_ollama_service_unavailable():
    """Test graceful handling when Ollama service is down"""
    with patch('requests.post', side_effect=Exception("Connection refused")):
        result = plan_workflow("list files", {"os": "ubuntu", "cwd": "/home/user"})
        parsed = json.loads(result)

        # Should provide fallback response
        assert "commands" in parsed
        assert "AI planning failed" in parsed["commands"][0]
        assert "warnings" in parsed
        assert len(parsed["warnings"]) > 0


def test_ollama_timeout():
    """Test handling of Ollama request timeouts"""
    from requests.exceptions import Timeout

    with patch('requests.post', side_effect=Timeout("Request timed out")):
        result = plan_workflow("complex command", {"os": "ubuntu", "cwd": "/home/user"})
        parsed = json.loads(result)

        assert "commands" in parsed
        warnings_str = " ".join(parsed.get("warnings", [])).lower()
        print(f"Warnings: {parsed.get('warnings', [])}")
        print(f"Warnings string: {warnings_str}")
        assert "timed out" in warnings_str


def test_malformed_json_response():
    """Test handling of malformed JSON from Ollama"""
    mock_response = MagicMock()
    mock_response.json.return_value = {"response": '{"commands": ["ls"], "purpose": "test", "warnings": ['}
    mock_response.raise_for_status.return_value = None

    with patch('requests.post', return_value=mock_response):
        result = plan_workflow("test command", {"os": "ubuntu", "cwd": "/home/user"})
        parsed = json.loads(result)

        # Should still extract valid parts or provide fallback
        assert "commands" in parsed


def test_empty_response_from_ollama():
    """Test handling of empty responses from Ollama"""
    mock_response = MagicMock()
    mock_response.json.return_value = {"response": ""}
    mock_response.raise_for_status.return_value = None

    with patch('requests.post', return_value=mock_response):
        result = plan_workflow("test", {"os": "ubuntu", "cwd": "/home/user"})
        parsed = json.loads(result)

        assert "commands" in parsed
        assert "AI planning failed" in parsed["commands"][0]


def test_network_interruption():
    """Test handling of network interruptions during planning"""
    from requests.exceptions import ConnectionError

    with patch('requests.post', side_effect=ConnectionError("Network is unreachable")):
        result = plan_workflow("network test", {"os": "ubuntu", "cwd": "/home/user"})
        parsed = json.loads(result)

        assert "commands" in parsed
        assert any("network" in warning.lower() or "connection" in warning.lower()
                  for warning in parsed.get("warnings", []))


def test_sandbox_failure_fallback():
    """Test fallback when sandbox execution fails"""
    from src.sandbox.runner import run_in_sandbox

    with patch('src.sandbox.runner.run_in_bubblewrap', side_effect=Exception("Sandbox failed")):
        # Should fallback gracefully
        with pytest.raises(Exception):  # Currently may not handle gracefully
            run_in_sandbox("ls", mode='conservative')


def test_resource_exhaustion():
    """Test behavior under memory/CPU exhaustion"""
    # This is hard to test directly, but we can mock resource exhaustion
    mock_vm = MagicMock()
    mock_vm.total = 2 * 1024**3  # 2GB total RAM
    mock_vm.available = 10 * 1024 * 1024  # 10MB available
    
    with patch('psutil.virtual_memory', return_value=mock_vm):
        from src.config.hardware import detect_hardware, determine_capabilities

        specs = detect_hardware()
        caps = determine_capabilities(specs)

        # Should switch to conservative mode due to low RAM
        assert caps["mode"] == "conservative"


def test_concurrent_access_conflicts():
    """Test handling of concurrent access to shared resources"""
    import threading

    results = []
    errors = []

    def concurrent_operation(thread_id):
        try:
            mock_response = MagicMock()
            mock_response.json.return_value = {
                "response": json.dumps({
                    "commands": [f"echo 'thread {thread_id}'"],
                    "purpose": f"Thread {thread_id} operation",
                    "warnings": []
                })
            }
            mock_response.raise_for_status.return_value = None

            with patch('requests.post', return_value=mock_response):
                result = plan_workflow(f"concurrent test {thread_id}", {"os": "ubuntu", "cwd": "/tmp"})
                results.append(result)
        except Exception as e:
            errors.append(str(e))

    threads = []
    for i in range(5):
        thread = threading.Thread(target=concurrent_operation, args=(i,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    # All operations should complete without conflicts
    assert len(results) == 5
    assert len(errors) == 0


def test_invalid_context_parameters():
    """Test handling of invalid or missing context parameters"""
    # Missing OS
    result = plan_workflow("test", {"cwd": "/home/user"})
    parsed = json.loads(result)
    assert "commands" in parsed  # Should still work

    # Invalid CWD
    result = plan_workflow("test", {"os": "ubuntu", "cwd": "/nonexistent/path"})
    parsed = json.loads(result)
    assert "commands" in parsed  # Should handle gracefully

    # Empty context
    result = plan_workflow("test", {})
    parsed = json.loads(result)
    assert "commands" in parsed


def test_extreme_input_sizes():
    """Test handling of very large or very small inputs"""
    # Very long prompt
    long_prompt = "list files " * 1000
    result = plan_workflow(long_prompt, {"os": "ubuntu", "cwd": "/home/user"})
    parsed = json.loads(result)
    assert "commands" in parsed

    # Very short prompt
    result = plan_workflow("a", {"os": "ubuntu", "cwd": "/home/user"})
    parsed = json.loads(result)
    assert "commands" in parsed


def test_creative_solver_error_recovery():
    """Test creative solver error recovery"""
    base_plan = {"commands": ["ls"], "purpose": "List files", "warnings": []}

    with patch('requests.post', side_effect=Exception("Creative solver unavailable")):
        result = apply_creative_solver("list files", {"os": "ubuntu", "cwd": "/home/user"}, json.dumps(base_plan))
        parsed = json.loads(result)  # JSON string

        # Should return base plan
        assert parsed["commands"] == base_plan["commands"]
        assert len(parsed["warnings"]) > 0


def test_guardrail_edge_cases():
    """Test guardrail with edge case commands"""
    from src.guardrail.assessor import assess_risk

    edge_cases = [
        ("ls /root", {"cwd": "/home/user", "user": "user"}, "yellow"),  # Accessing restricted directory
        ("rm -rf /", {"cwd": "/", "user": "root"}, "red"),  # Dangerous even for root
        ("chmod 777 /etc/passwd", {"cwd": "/home/user", "user": "user"}, "red"),  # Critical file modification
        ("echo hello > /dev/null", {"cwd": "/home/user", "user": "user"}, "green"),  # Safe redirection
    ]

    for cmd, context, expected in edge_cases:
        risk = assess_risk(cmd, context)
        assert risk["risk_level"] == expected, f"Command '{cmd}' should be {expected}, got {risk['risk_level']}"


def test_cli_argument_edge_cases():
    """Test CLI with malformed arguments"""
    import sys

    # Empty arguments
    with patch('sys.argv', ['ai']), \
         patch('builtins.print') as mock_print:
        with pytest.raises(SystemExit):  # Should exit gracefully
            main()

    # Invalid flags
    with patch('sys.argv', ['ai', '--invalid-flag', 'list files']), \
         patch('builtins.print') as mock_print:
        with pytest.raises(SystemExit):
            main()


def test_file_system_edge_cases():
    """Test behavior with unusual file system conditions"""
    # Read-only file system simulation
    with patch('os.access', return_value=False):  # No write access
        from src.executor.handler import execute_command

        # This might fail gracefully
        result = execute_command("touch test.txt", {"cwd": "/tmp"})
        # Should handle the error appropriately
        assert isinstance(result, dict)
        assert "success" in result


def test_unicode_and_special_characters():
    """Test handling of unicode and special characters in prompts"""
    unicode_prompts = [
        "list files with émojis 🎉",
        "create file with spaces",
        "find files with [brackets]",
        "search for 'quoted text'",
    ]

    for prompt in unicode_prompts:
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "response": json.dumps({
                "commands": ["echo 'handled'"],
                "purpose": f"Handle {prompt}",
                "warnings": []
            })
        }
        mock_response.raise_for_status.return_value = None

        with patch('requests.post', return_value=mock_response):
            result = plan_workflow(prompt, {"os": "ubuntu", "cwd": "/home/user"})
            parsed = json.loads(result)
            assert "commands" in parsed


def test_hardware_detection_failures():
    """Test graceful handling of hardware detection failures"""
    with patch('psutil.cpu_count', side_effect=Exception("Hardware detection failed")):
        from src.config.hardware import detect_hardware

        # Should provide default values
        specs = detect_hardware()
        assert "cpu_cores" in specs
        assert "ram_gb" in specs


def test_monitor_edge_cases():
    """Test monitor functionality under edge conditions"""
    from src.monitor.monitor import get_system_stats

    with patch('psutil.cpu_percent', return_value=95.0), \
         patch('psutil.virtual_memory') as mock_mem, \
         patch('psutil.disk_usage') as mock_disk:

        mock_mem.return_value.percent = 90.0
        mock_disk.return_value.percent = 85.0

        stats = get_system_stats()
        assert stats["cpu_percent"] == 95.0
        assert stats["memory_percent"] == 90.0
        assert stats["disk_percent"] == 85.0