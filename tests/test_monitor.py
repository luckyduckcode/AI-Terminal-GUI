import json
import pytest
from unittest.mock import patch, MagicMock
from src.monitor.monitor import get_ai_terminal_processes, get_podman_stats

@patch('psutil.process_iter')
def test_get_ai_terminal_processes(mock_iter):
    mock_proc1 = MagicMock()
    mock_proc1.info = {'pid': 123, 'name': 'ollama', 'cpu_percent': 10.5, 'memory_info': MagicMock(), 'cmdline': ['ollama', 'serve']}
    mock_proc1.info['memory_info'].rss = 100 * 1024 * 1024

    mock_proc2 = MagicMock()
    mock_proc2.info = {'pid': 456, 'name': 'python', 'cpu_percent': 5.0, 'memory_info': MagicMock(), 'cmdline': ['python', 'ai-terminal']}
    mock_proc2.info['memory_info'].rss = 200 * 1024 * 1024

    mock_proc3 = MagicMock()
    mock_proc3.info = {'pid': 789, 'name': 'other', 'cpu_percent': 1.0, 'memory_info': None, 'cmdline': ['other']}

    mock_iter.return_value = [mock_proc1, mock_proc2, mock_proc3]

    processes = get_ai_terminal_processes()
    assert len(processes) == 2
    assert processes[0]['name'] == 'ollama'
    assert processes[1]['name'] == 'python'

@patch('subprocess.run')
def test_get_podman_stats_success(mock_run):
    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = '[{"name": "test_container", "cpu_percent": 15.5, "mem_usage": "256MB"}]'
    mock_run.return_value = mock_result

    stats = get_podman_stats()
    assert len(stats) == 1
    assert stats[0]['name'] == 'test_container'

@patch('subprocess.run')
def test_get_podman_stats_failure(mock_run):
    mock_run.side_effect = Exception("Command failed")

    stats = get_podman_stats()
    assert stats == []

@patch('subprocess.run')
def test_get_podman_stats_nonzero_exit(mock_run):
    mock_result = MagicMock()
    mock_result.returncode = 1
    mock_run.return_value = mock_result

    stats = get_podman_stats()
    assert stats == []