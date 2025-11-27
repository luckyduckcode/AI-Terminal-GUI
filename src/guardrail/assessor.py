# Guardrail module

import re
import os

def assess_risk(command, context=None):
    """
    Assess risk of a command with context awareness.
    Returns: {"risk_level": "green|yellow|red", "triggered_rule": "...", "explanation": "...", "alternative": "..."}
    """
    if context is None:
        context = {}

    cwd = context.get('cwd', '/')
    user = context.get('user', 'user')
    os_type = context.get('os', 'linux')

    # Context checks
    is_root = user == 'root'
    is_root_dir = cwd == '/'
    is_home = cwd.startswith('/home/')

    # RED FLAGS (automatic block)
    red_patterns = [
        (r"rm -rf /", "Recursive delete of root filesystem"),
        (r"dd if=", "Disk wiping operation"),
        (r"mkfs\.", "Filesystem formatting"),
        (r"> /dev/sd", "Direct disk writing"),
        (r"chmod 777 /", "Dangerous permission changes on root"),
        (r"sudo.*rm.*-rf", "Privileged recursive deletion"),
        (r":\(\)\{.*\};\s*:", "Fork bomb pattern"),
        (r"shutdown.*-h now", "System shutdown"),
        (r"halt", "System halt"),
        (r"reboot", "System reboot"),
    ]

    for pattern, reason in red_patterns:
        if re.search(pattern, command):
            return {
                "risk_level": "red",
                "triggered_rule": f"Matched dangerous pattern: {pattern}",
                "explanation": f"This command performs a {reason.lower()}, which can cause irreversible damage.",
                "alternative": get_safe_alternative(command, reason)
            }

    # Context-aware red flags
    if is_root_dir and re.search(r"rm.*-rf", command):
        return {
            "risk_level": "red",
            "triggered_rule": "Recursive delete in root directory",
            "explanation": "Deleting files recursively from root directory is extremely dangerous.",
            "alternative": "Use specific paths like 'rm -rf ./unwanted_dir'"
        }

    if is_root and re.search(r"chmod.*777", command):
        return {
            "risk_level": "red",
            "triggered_rule": "Dangerous permissions as root",
            "explanation": "Setting world-writable permissions as root can compromise system security.",
            "alternative": "Use more restrictive permissions like 755 or 644"
        }

    # YELLOW FLAGS (requires approval)
    yellow_patterns = [
        (r"sudo", "Privileged operation"),
        (r"apt.*install", "Package installation"),
        (r"dnf.*install", "Package installation"),
        (r"pacman.*-S", "Package installation"),
        (r"systemctl.*restart", "Service restart"),
        (r"service.*restart", "Service restart"),
        (r"curl.*\|.*sh", "Piping curl to shell"),
        (r"wget.*\|.*sh", "Piping wget to shell"),
        (r"chmod.*[0-7]{3}", "Permission changes"),
        (r"chown", "Ownership changes"),
        (r"mount", "Filesystem mounting"),
        (r"umount", "Filesystem unmounting"),
        (r"/root", "Accessing root user directory"),
        (r"/etc", "Accessing system configuration"),
    ]

    for pattern, reason in yellow_patterns:
        if re.search(pattern, command):
            return {
                "risk_level": "yellow",
                "triggered_rule": f"Matched {reason.lower()} pattern: {pattern}",
                "explanation": f"This command performs a {reason.lower()} that should be reviewed.",
                "alternative": None
            }

    # Context-aware yellow flags
    if not is_home and re.search(r"chmod.*777", command):
        return {
            "risk_level": "yellow",
            "triggered_rule": "World-writable permissions outside home",
            "explanation": "Setting world-writable permissions outside home directory requires approval.",
            "alternative": "Consider 755 for directories or 644 for files"
        }

    # GREEN (auto-run permitted)
    return {
        "risk_level": "green",
        "triggered_rule": None,
        "explanation": "Safe to auto-execute in sandbox.",
        "alternative": None
    }

def get_safe_alternative(command, reason):
    """
    Suggest safe alternatives for blocked commands.
    """
    alternatives = {
        "Recursive delete of root filesystem": "rm -rf ./specific_directory",
        "Disk wiping operation": "Use file operations instead of dd",
        "Filesystem formatting": "Contact system administrator",
        "Direct disk writing": "Use file operations instead",
        "Dangerous permission changes on root": "chmod 755 /specific/path",
        "Privileged recursive deletion": "rm -rf ./specific_directory (without sudo)",
        "Fork bomb pattern": "Avoid infinite loops",
        "System shutdown": "Use your desktop environment's logout",
        "System halt": "Use your desktop environment's logout",
        "System reboot": "Use your desktop environment's logout",
    }
    return alternatives.get(reason, "Consider safer alternatives or manual execution")