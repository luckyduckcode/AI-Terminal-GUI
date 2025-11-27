# Sandbox module

import subprocess
import os

def run_in_sandbox(command, mode='experimental'):
    """
    Run command in a sandbox.
    mode: 'conservative' (bubblewrap), 'hybrid' (bubblewrap with limits), 'experimental' (podman)
    """
    if mode == 'experimental':
        return run_in_podman(command)
    else:
        return run_in_bubblewrap(command)

def run_in_bubblewrap(command):
    """
    Run command in bubblewrap sandbox.
    """
    cwd = os.getcwd()
    home_dir = os.path.expanduser("~")
    desktop_dir = os.path.join(home_dir, "Desktop")
    
    # Ensure desktop directory exists
    os.makedirs(desktop_dir, exist_ok=True)
    
    # Basic sandbox: read-only /, writable cwd, home, and desktop
    bwrap_cmd = [
        "bwrap",
        "--ro-bind", "/", "/",  # Read-only root
        "--bind", cwd, cwd,    # Writable cwd
        "--bind", "/tmp", "/tmp",  # Writable tmp
        "--bind", home_dir, home_dir,  # Writable home directory
        "--chdir", cwd,
        "--unshare-all",  # Isolate namespaces
        "--die-with-parent",
        "bash", "-c", command
    ]
    result = subprocess.run(bwrap_cmd, capture_output=True, text=True)
    return result.stdout, result.stderr, result.returncode

def run_in_podman(command):
    """
    Run command in Podman container for maximum isolation.
    """
    cwd = os.getcwd()
    # Use a minimal container, bind mount cwd
    podman_cmd = [
        "podman", "run", "--rm",
        "-v", f"{cwd}:{cwd}",  # Bind mount cwd
        "--workdir", cwd,
        "--network", "none",  # No network
        "--memory", "512m",   # Memory limit
        "--cpus", "0.5",      # CPU limit
        "docker.io/library/alpine:latest",  # Minimal image
        "sh", "-c", command
    ]
    result = subprocess.run(podman_cmd, capture_output=True, text=True)
    return result.stdout, result.stderr, result.returncode