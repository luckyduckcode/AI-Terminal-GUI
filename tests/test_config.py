import json
import os
import pytest
import tempfile
from unittest.mock import patch, MagicMock
from src.config.hardware import detect_gpu, detect_hardware, determine_capabilities, load_config, save_config, get_setting, CONFIG_FILE

@patch('subprocess.run')
def test_detect_gpu_nvidia(mock_run):
    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_run.return_value = mock_result

    assert detect_gpu() == "nvidia"

@patch('subprocess.run')
def test_detect_gpu_none(mock_run):
    mock_run.side_effect = FileNotFoundError

    assert detect_gpu() == "none"

@patch('src.config.hardware.detect_gpu')
@patch('psutil.cpu_count')
@patch('psutil.virtual_memory')
@patch('psutil.disk_usage')
def test_detect_hardware(mock_disk, mock_mem, mock_cpu, mock_gpu):
    mock_cpu.return_value = 8
    mock_mem.return_value.total = 16 * 1024**3
    mock_disk.return_value.total = 500 * 1024**3
    mock_gpu.return_value = "nvidia"

    specs = detect_hardware()
    assert specs["cpu_cores"] == 8
    assert specs["ram_gb"] == 16.0
    assert specs["disk_gb"] == 500.0
    assert specs["gpu"] == "nvidia"

def test_determine_capabilities_high_end():
    specs = {"ram_gb": 32, "cpu_cores": 16}
    caps = determine_capabilities(specs)
    assert caps["mode"] == "experimental"
    assert caps["model"] == "llama3.2:7b"
    assert caps["podman_memory"] == "8g"

def test_determine_capabilities_mid():
    specs = {"ram_gb": 12, "cpu_cores": 4}
    caps = determine_capabilities(specs)
    assert caps["mode"] == "hybrid"
    assert caps["model"] == "llama3.2:3b"

def test_determine_capabilities_low():
    specs = {"ram_gb": 4, "cpu_cores": 1}
    caps = determine_capabilities(specs)
    assert caps["mode"] == "conservative"
    assert caps["model"] == "llama3.2:1b"

@patch('src.config.hardware.detect_hardware')
@patch('src.config.hardware.save_config')
def test_load_config_creates_new(mock_save, mock_detect):
    mock_detect.return_value = {"ram_gb": 8, "cpu_cores": 2}

    with patch('os.path.exists', return_value=False):
        config = load_config()
        assert config["mode"] == "hybrid"
        mock_save.assert_called_once()

@patch('builtins.open')
@patch('os.path.exists')
def test_load_config_existing(mock_exists, mock_open):
    mock_exists.return_value = True
    mock_file = MagicMock()
    mock_file.__enter__.return_value.read.return_value = '{"mode": "conservative"}'
    mock_open.return_value = mock_file

    config = load_config()
    assert config["mode"] == "conservative"

def test_save_config():
    with tempfile.TemporaryDirectory() as tmpdir:
        config_file = os.path.join(tmpdir, "config.json")
        with patch('src.config.hardware.CONFIG_FILE', config_file):
            config = {"mode": "test"}
            save_config(config)
            with open(config_file, 'r') as f:
                saved = json.load(f)
            assert saved == config

@patch('src.config.hardware.load_config')
def test_get_setting(mock_load):
    mock_load.return_value = {"model": "llama3.2:3b"}
    assert get_setting("model") == "llama3.2:3b"