import json
import time
import pytest
import psutil
from unittest.mock import patch, MagicMock
from src.ai_planning.planner import plan_workflow


@pytest.mark.benchmark
def test_planning_response_time_simple(benchmark):
    """Benchmark response time for simple prompts"""
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "response": json.dumps({
            "commands": ["ls"],
            "purpose": "List files",
            "warnings": []
        })
    }
    mock_response.raise_for_status.return_value = None

    def run_simple_plan():
        with patch('requests.post', return_value=mock_response):
            return plan_workflow("list files", {"os": "ubuntu", "cwd": "/home/user"})

    result = benchmark(run_simple_plan)
    parsed = json.loads(result)

    # Verify result is valid
    assert "commands" in parsed
    assert len(parsed["commands"]) > 0

    # Performance assertions
    assert benchmark.stats.mean < 1.0, f"Simple planning too slow: {benchmark.stats.mean:.3f}s"


@pytest.mark.benchmark
def test_planning_response_time_complex(benchmark):
    """Benchmark response time for complex prompts"""
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "response": json.dumps({
            "commands": ["find /home -name '*.py' -exec grep 'import' {} +", "sort", "uniq -c"],
            "purpose": "Analyze Python imports across home directory",
            "warnings": ["This may take time on large directories"]
        })
    }
    mock_response.raise_for_status.return_value = None

    def run_complex_plan():
        with patch('requests.post', return_value=mock_response):
            return plan_workflow("analyze python imports in home directory", {"os": "ubuntu", "cwd": "/home/user"})

    result = benchmark(run_complex_plan)
    parsed = json.loads(result)

    assert "commands" in parsed
    assert len(parsed["commands"]) > 0

    # Complex operations can be slower but should still be reasonable
    assert benchmark.stats.mean < 3.0, f"Complex planning too slow: {benchmark.stats.mean:.3f}s"


@pytest.mark.benchmark
def test_creative_solver_performance(benchmark):
    """Benchmark creative solver performance"""
    from src.ai_planning.planner import apply_creative_solver

    base_plan = {
        "commands": ["mkdir project", "cd project"],
        "purpose": "Set up project directory",
        "warnings": []
    }

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "response": json.dumps({
            "commands": ["mkdir project", "cd project", "git init", "echo 'Project setup complete'"],
            "purpose": "Enhanced project setup with git",
            "warnings": []
        })
    }
    mock_response.raise_for_status.return_value = None

    def run_creative_solver():
        with patch('requests.post', return_value=mock_response):
            return apply_creative_solver("set up project", {"os": "ubuntu", "cwd": "/home/user"}, json.dumps(base_plan))

    result = benchmark(run_creative_solver)
    parsed = json.loads(result)  # JSON string

    assert len(parsed["commands"]) >= len(base_plan["commands"])
    assert benchmark.stats.mean < 2.0, f"Creative solver too slow: {benchmark.stats.mean:.3f}s"


def test_memory_usage_during_planning():
    """Test memory usage during planning operations"""
    process = psutil.Process()
    initial_memory = process.memory_info().rss / 1024 / 1024  # MB

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "response": json.dumps({
            "commands": ["ls -la", "pwd", "whoami"],
            "purpose": "System information gathering",
            "warnings": []
        })
    }
    mock_response.raise_for_status.return_value = None

    with patch('requests.post', return_value=mock_response):
        start_time = time.time()
        result = plan_workflow("show system status", {"os": "ubuntu", "cwd": "/home/user"})
        end_time = time.time()

        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_delta = final_memory - initial_memory

        parsed = json.loads(result)
        assert "commands" in parsed

        # Memory usage should be reasonable (< 50MB increase)
        assert memory_delta < 50, f"Excessive memory usage: +{memory_delta:.1f}MB"

        # Operation should complete in reasonable time
        duration = end_time - start_time
        assert duration < 2.0, f"Operation too slow: {duration:.3f}s"


def test_cpu_usage_during_planning():
    """Test CPU usage during planning operations"""
    def run_multiple_plans():
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "response": json.dumps({
                "commands": ["echo 'test'"],
                "purpose": "Test command",
                "warnings": []
            })
        }
        mock_response.raise_for_status.return_value = None

        with patch('requests.post', return_value=mock_response):
            for i in range(10):
                plan_workflow(f"test command {i}", {"os": "ubuntu", "cwd": "/home/user"})

    start_time = time.time()
    run_multiple_plans()
    end_time = time.time()

    duration = end_time - start_time
    # 10 operations should complete in reasonable time
    assert duration < 5.0, f"Batch operations too slow: {duration:.3f}s"


@pytest.mark.parametrize("concurrent_users", [1, 5, 10])
def test_scalability_concurrent_users(concurrent_users):
    """Test scalability with multiple concurrent users"""
    import threading

    results = []
    errors = []

    def user_session(user_id):
        try:
            mock_response = MagicMock()
            mock_response.json.return_value = {
                "response": json.dumps({
                    "commands": [f"echo 'User {user_id}'"],
                    "purpose": f"User {user_id} command",
                    "warnings": []
                })
            }
            mock_response.raise_for_status.return_value = None

            with patch('requests.post', return_value=mock_response):
                result = plan_workflow(f"user {user_id} request", {"os": "ubuntu", "cwd": f"/home/user{user_id}"})
                results.append(result)
        except Exception as e:
            errors.append(e)

    threads = []
    start_time = time.time()

    # Start concurrent users
    for i in range(concurrent_users):
        thread = threading.Thread(target=user_session, args=(i,))
        threads.append(thread)
        thread.start()

    # Wait for all to complete
    for thread in threads:
        thread.join()

    end_time = time.time()
    total_time = end_time - start_time

    # All operations should succeed
    assert len(results) == concurrent_users, f"Only {len(results)}/{concurrent_users} operations succeeded"
    assert len(errors) == 0, f"Errors occurred: {errors}"

    # Performance should scale reasonably
    avg_time_per_user = total_time / concurrent_users
    assert avg_time_per_user < 1.0, f"Poor scalability: {avg_time_per_user:.3f}s per user"


def test_resource_limits_enforcement():
    """Test that resource limits are properly enforced"""
    from src.config.hardware import detect_hardware, determine_capabilities

    # Mock limited hardware
    with patch('psutil.cpu_count', return_value=1), \
         patch('psutil.virtual_memory') as mock_mem, \
         patch('psutil.disk_usage') as mock_disk, \
         patch('src.config.hardware.detect_gpu', return_value='none'):

        mock_mem.return_value.total = 1 * 1024**3  # 1GB RAM
        mock_disk.return_value.total = 10 * 1024**3  # 10GB disk

        specs = detect_hardware()
        caps = determine_capabilities(specs)

        # Should select conservative mode for limited hardware
        assert caps["mode"] == "conservative"
        assert caps["model"] == "llama3.2:1b"  # Smaller model for limited resources


@pytest.mark.benchmark
def test_end_to_end_workflow_performance(benchmark):
    """Benchmark complete workflow from CLI to execution"""
    from src.cli.main import main
    import sys

    def run_full_workflow():
        with patch('src.cli.main.plan_workflow') as mock_plan, \
             patch('src.cli.main.assess_risk', return_value={"risk_level": "green", "explanation": "Safe"}), \
             patch('src.cli.main.execute_workflow', return_value=None), \
             patch('os.getcwd', return_value='/tmp'), \
             patch('builtins.open') as mock_open, \
             patch('pwd.getpwuid') as mock_pwd, \
             patch('os.getuid', return_value=1000), \
             patch('sys.argv', ['ai', 'list', 'files']), \
             patch('builtins.print'):

            # Mock user and OS detection
            mock_pw = MagicMock()
            mock_pw.pw_name = 'testuser'
            mock_pwd.return_value = mock_pw

            mock_file = MagicMock()
            mock_file.__enter__.return_value.__iter__.return_value = ['ID=ubuntu']
            mock_open.return_value = mock_file

            mock_plan.return_value = json.dumps({
                "commands": ["ls"],
                "purpose": "List files",
                "warnings": []
            })

            main()

    benchmark(run_full_workflow)


def test_performance_under_load():
    """Test performance stability under continuous load"""
    import statistics

    response_times = []

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "response": json.dumps({
            "commands": ["echo 'load test'"],
            "purpose": "Load testing",
            "warnings": []
        })
    }
    mock_response.raise_for_status.return_value = None

    with patch('requests.post', return_value=mock_response):
        for i in range(20):
            start = time.time()
            plan_workflow(f"load test {i}", {"os": "ubuntu", "cwd": "/home/user"})
            end = time.time()
            response_times.append(end - start)

    avg_time = statistics.mean(response_times)
    max_time = max(response_times)
    std_dev = statistics.stdev(response_times)

    # Performance should be consistent
    assert avg_time < 0.5, f"Average response too slow: {avg_time:.3f}s"
    assert max_time < 2.0, f"Max response too slow: {max_time:.3f}s"
    assert std_dev < 0.2, f"Performance too variable: std_dev={std_dev:.3f}s"