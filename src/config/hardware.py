# Hardware Detection and Configuration

import os
import json
import psutil
import subprocess

CONFIG_FILE = os.path.expanduser("~/.ai-terminal/config.json")

def detect_gpu():
    """
    Detect GPU type.
    """
    try:
        result = subprocess.run(["nvidia-smi"], capture_output=True, timeout=5)
        if result.returncode == 0:
            return "nvidia"
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    return "none"

def detect_hardware():
    """
    Detect system hardware specs.
    Returns dict with CPU cores, RAM GB, disk space, etc.
    """
    try:
        cpu_cores = psutil.cpu_count(logical=True)
    except Exception:
        cpu_cores = 2  # Default fallback
    
    try:
        ram_gb = round(psutil.virtual_memory().total / (1024**3), 1)
    except Exception:
        ram_gb = 8.0  # Default fallback
    
    try:
        disk_gb = round(psutil.disk_usage('/').total / (1024**3), 1)
    except Exception:
        disk_gb = 50.0  # Default fallback
    
    try:
        gpu = detect_gpu()
    except Exception:
        gpu = "none"
    
    specs = {
        "cpu_cores": cpu_cores,
        "ram_gb": ram_gb,
        "disk_gb": disk_gb,
        "gpu": gpu
    }
    return specs

def determine_capabilities(specs):
    """
    Based on hardware, set capabilities like model size, modes, limits.
    """
    ram = specs["ram_gb"]
    cores = specs["cpu_cores"]

    if ram >= 16 and cores >= 4:
        return {
            "mode": "experimental",
            "model": "llama3.2:7b",  # Larger model
            "podman_memory": "8g",
            "podman_cpus": "2.0",
            "parallel_workflows": True
        }
    elif ram >= 8 and cores >= 2:
        return {
            "mode": "hybrid",
            "model": "llama3.2:3b",  # Current model
            "podman_memory": "6g",
            "podman_cpus": "1.0",
            "parallel_workflows": False
        }
    else:
        return {
            "mode": "conservative",
            "model": "llama3.2:1b",  # Smaller model if available
            "podman_memory": "4g",
            "podman_cpus": "0.5",
            "parallel_workflows": False
        }

def load_config():
    """
    Load user config, or create default based on hardware.
    """
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    else:
        specs = detect_hardware()
        config = determine_capabilities(specs)
        config["hardware"] = specs
        save_config(config)
        return config

def save_config(config):
    """
    Save config to file.
    """
    os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=4)

def get_setting(key):
    """
    Get a setting from config.
    """
    config = load_config()
    return config.get(key)

# On import, ensure config exists
load_config()