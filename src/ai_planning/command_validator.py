# Command Validation and Correction Module

import re
import os
import subprocess

def validate_and_correct_command(command, context=None):
    """
    Validate a command and suggest corrections for common issues.
    Returns: {"valid": bool, "corrected": str, "suggestions": [str], "warnings": [str]}
    """
    if context is None:
        context = {}
    
    corrected = command
    suggestions = []
    warnings = []
    
    # Check for common typos and corrections
    corrections = {
        r'\bls\s+(-)?l\s+(-)?a\b': 'ls -la',
        r'\bls\s+(-)?a\s+(-)?l\b': 'ls -la',
        r'\bgrep\s+(-)?r\b': 'grep -r',
        r'\bfind\s+\.\s+-name\b': 'find . -name',
        r'\bchmod\s+777\b': 'chmod 755',  # Suggest safer permissions
        r'\brm\s+-rf\s+/\b': 'rm -rf ./',  # Prevent root deletion
        r'\bmkdir\b': 'mkdir -p',  # Add -p for safety
        r'\btouch\s+\.\w+\s*$': lambda m: f'mkdir -p {os.path.dirname(m.group(0).split()[1])} && touch {m.group(0).split()[1]}' if '/' in m.group(0).split()[1] else m.group(0),
    }
    
    for pattern, replacement in corrections.items():
        if re.search(pattern, command):
            if callable(replacement):
                corrected = replacement(re.search(pattern, command))
            else:
                corrected = re.sub(pattern, replacement, command)
            suggestions.append(f"Consider: {corrected}")
    
    # Check for dangerous patterns
    dangerous_patterns = [
        (r'\brm\s+-rf\s+/.*', 'Recursive deletion from root'),
        (r'\bdd\s+if=.*', 'Disk imaging operation'),
        (r'\b>\s*/dev/sd', 'Writing to disk device'),
        (r'\bsudo\s+.*rm\s+-rf', 'Privileged recursive deletion'),
    ]
    
    for pattern, warning in dangerous_patterns:
        if re.search(pattern, command):
            warnings.append(f"Dangerous operation detected: {warning}")
    
    # Check command availability
    cmd_parts = command.split()
    if cmd_parts:
        base_cmd = cmd_parts[0]
        try:
            result = subprocess.run(['which', base_cmd], capture_output=True, text=True, timeout=5)
            if result.returncode != 0:
                suggestions.append(f"Command '{base_cmd}' may not be available. Consider installing it.")
        except:
            pass
    
    # Path validation
    paths_in_cmd = re.findall(r'[\'"]?(/[^\'"\s]+)[\'"]?', command)
    for path in paths_in_cmd:
        path = path.strip("'\"")
        if not os.path.exists(path) and not path.startswith('~'):
            # Check if it's a relative path
            full_path = os.path.join(context.get('cwd', '/'), path)
            if not os.path.exists(full_path):
                warnings.append(f"Path may not exist: {path}")
    
    return {
        "valid": len(warnings) == 0,
        "corrected": corrected,
        "suggestions": suggestions,
        "warnings": warnings
    }

def enhance_command(command, context=None):
    """
    Enhance a command with better options, safety checks, etc.
    """
    if context is None:
        context = {}
    
    enhanced = command
    
    # Add safety checks only for potentially destructive commands
    if command.startswith('rm ') and '-rf' not in command:
        parts = command.split()
        if len(parts) > 1 and not parts[1].startswith('-'):
            target = parts[1]
            enhanced = f"test -e '{target}' && {command} || echo 'Target does not exist: {target}'"
    
    # Add color and formatting only for basic commands
    if command.strip() == 'ls':
        enhanced = 'ls -la --color=auto'
    elif command.strip() == 'ps':
        enhanced = 'ps aux | head -20'
    elif command.startswith('grep ') and '--color' not in command and '-r' not in command:
        # Add color for grep
        enhanced = command.replace('grep ', 'grep --color=auto ', 1)
    
    # Add error handling only for complex commands
    if ('|' in command or '>' in command) and '||' not in command and not command.startswith('test '):
        enhanced = f"{enhanced} || echo 'Command failed'"
    
    return enhanced