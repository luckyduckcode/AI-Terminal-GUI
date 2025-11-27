import pytest
from unittest.mock import patch, MagicMock
from src.sandbox.runner import run_in_sandbox, run_in_bubblewrap, run_in_podman

def test_run_in_sandbox_experimental():
    with patch('src.sandbox.runner.run_in_podman') as mock_podman:
        mock_podman.return_value = ("stdout", "stderr", 0)
        stdout, stderr, code = run_in_sandbox("ls", mode='experimental')
        mock_podman.assert_called_once_with("ls")
        assert stdout == "stdout"
        assert stderr == "stderr"
        assert code == 0

def test_run_in_sandbox_conservative():
    with patch('src.sandbox.runner.run_in_bubblewrap') as mock_bwrap:
        mock_bwrap.return_value = ("out", "err", 1)
        stdout, stderr, code = run_in_sandbox("pwd", mode='conservative')
        mock_bwrap.assert_called_once_with("pwd")
        assert stdout == "out"

def test_run_in_sandbox_hybrid():
    with patch('src.sandbox.runner.run_in_bubblewrap') as mock_bwrap:
        mock_bwrap.return_value = ("hybrid out", "", 0)
        stdout, stderr, code = run_in_sandbox("echo test", mode='hybrid')
        mock_bwrap.assert_called_once_with("echo test")

@patch('os.getcwd')
@patch('subprocess.run')
def test_run_in_bubblewrap(mock_run, mock_getcwd):
    mock_getcwd.return_value = "/home/user"
    mock_result = MagicMock()
    mock_result.stdout = "output"
    mock_result.stderr = "error"
    mock_result.returncode = 0
    mock_run.return_value = mock_result

    stdout, stderr, code = run_in_bubblewrap("ls -la")

    mock_run.assert_called_once()
    args = mock_run.call_args[0][0]
    assert args[0] == "bwrap"
    assert "--ro-bind" in args
    assert "/home/user" in args
    assert "bash" in args
    assert args[-1] == "ls -la"

    assert stdout == "output"
    assert stderr == "error"
    assert code == 0

@patch('os.getcwd')
@patch('subprocess.run')
def test_run_in_podman(mock_run, mock_getcwd):
    mock_getcwd.return_value = "/workspace"
    mock_result = MagicMock()
    mock_result.stdout = "podman output"
    mock_result.stderr = ""
    mock_result.returncode = 0
    mock_run.return_value = mock_result

    stdout, stderr, code = run_in_podman("pwd")

    mock_run.assert_called_once()
    args = mock_run.call_args[0][0]
    assert args[0] == "podman"
    assert "run" in args
    assert "--rm" in args
    assert "/workspace" in args
    assert "docker.io/library/alpine:latest" in args
    assert args[-1] == "pwd"

    assert stdout == "podman output"
    assert code == 0