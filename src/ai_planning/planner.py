# AI Planning module

import json
import requests
import re
from .command_validator import validate_and_correct_command, enhance_command
from .man_indexer import get_man_indexer

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"

def generate_initial_plan(instruction, context):
    """Generate the initial workflow plan with retry logic and RAG"""
    max_retries = 2
    
    # Get relevant documentation using RAG
    indexer = get_man_indexer()
    relevant_docs = indexer.search_relevant_docs(instruction, top_k=2)
    docs_context = ""
    if relevant_docs:
        docs_context = "Relevant command documentation:\n"
        for doc in relevant_docs:
            docs_context += f"- {doc['command']}: {doc['content'][:300]}...\n"
        docs_context += "\n"
    
    for attempt in range(max_retries + 1):
        try:
            history_context = ""
            if context.get('history'):
                history_context = f"Recent shell history: {context['history'][-5:]}\n"  # Last 5 commands
            
            env_context = ""
            if context.get('env'):
                env_context = f"Environment: {context['env']}\n"
            
            prompt = f"""
You are an expert AI assistant for Linux terminal operations. Convert natural language instructions into safe, accurate shell commands.

IMPORTANT RULES:
- Use absolute paths when possible: ~/Desktop/filename.txt or /home/user/file.txt
- For file operations: touch for empty files, mkdir -p for directories
- For listing: ls -la for detailed, ls for simple
- For searching: find . -name "pattern" or grep -r "text" .
- For processes: ps aux | grep name, kill PID, top
- For packages: apt update, apt install package (Ubuntu/Debian)
- For text editing: nano/vim filename, sed, awk
- For permissions: chmod 755 file, chown user:group file
- For networking: ping host, curl url, wget url
- For system info: df -h, free -h, uname -a, whoami
- Keep commands simple but complete
- Use pipes and redirection when appropriate: command | grep filter > output.txt
- Chain commands with && for sequences: cmd1 && cmd2
- Use quotes for paths with spaces: "/path with spaces/file.txt"

EXAMPLES:
- "list files" → ["ls -la"]
- "create folder backup" → ["mkdir -p backup"]
- "find large files" → ["find . -size +100M -ls"]
- "check disk space" → ["df -h"]
- "install python package" → ["pip install package_name"]
- "show running processes" → ["ps aux"]
- "search for text in files" → ["grep -r 'search_text' ."]
- "download file from url" → ["wget https://example.com/file.zip"]

User instruction: {instruction}
Context: OS={context.get('os', 'linux')}, CWD={context.get('cwd', '/')}, User={context.get('user', 'user')}
{history_context}{env_context}{docs_context}

Return ONLY a valid JSON object with:
- "commands": array of shell commands (strings)
- "purpose": brief description of the workflow
- "warnings": array of potential issues or notes

Do not include any other text, explanations, or formatting. Start with {{ and end with }}.
"""

            payload = {
                "model": "llama3.2:3b",
                "prompt": prompt,
                "stream": False
            }

            response = requests.post(OLLAMA_URL, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            generated_text = result.get("response", "").strip()

            # Try to parse as JSON
            try:
                parsed = json.loads(generated_text)
                # Post-process commands to fix common issues
                parsed["commands"] = fix_command_issues(parsed["commands"], context)
                return json.dumps(parsed)
            except json.JSONDecodeError:
                # Try to extract JSON from text
                import re
                json_match = re.search(r'\{.*\}', generated_text, re.DOTALL)
                if json_match:
                    extracted = json_match.group(0)
                    parsed = json.loads(extracted)
                    parsed["commands"] = fix_command_issues(parsed["commands"], context)
                    return json.dumps(parsed)
                else:
                    if attempt < max_retries:
                        continue  # Retry
                    raise ValueError("No JSON found in response")
        except Exception as e:
            if attempt < max_retries:
                continue  # Retry
            # Fallback to mock
            return json.dumps({
                "commands": ["echo 'AI planning failed'"],
                "purpose": f"Execute: {instruction}",
                "warnings": [f"Error after {max_retries + 1} attempts: {str(e)}"]
            })

def apply_creative_solver(instruction, context, initial_plan_json):
    """Apply creative problem solving to improve the initial plan"""
    try:
        initial_plan = json.loads(initial_plan_json)
    except:
        return initial_plan_json  # Return as-is if parsing fails

    # Creative problem solving prompt
    history_context = ""
    if context.get('history'):
        history_context = f"Recent commands: {context['history'][-3:]}\n"
    
    prompt = f"""
You are an advanced AI assistant for Linux terminal operations. Analyze and improve the initial command plan.

Original instruction: {instruction}
Context: OS={context.get('os', 'linux')}, CWD={context.get('cwd', '/')}, User={context.get('user', 'user')}
{history_context}
Initial plan: {initial_plan_json}

IMPROVEMENT TASKS:
1. Add error checking: test -f file, test -d dir, command || echo "Failed"
2. Optimize performance: use faster alternatives, parallel execution with &
3. Add safety: confirm destructive operations, use --dry-run when available
4. Enhance functionality: add related commands, better output formatting
5. Handle edge cases: check if files exist, handle permissions
6. Use modern tools: ripgrep instead of grep, fd instead of find, bat instead of cat
7. Add verification: check command success, show results
8. Improve UX: add progress indicators, color output, structured output

EXAMPLES OF IMPROVEMENTS:
- Basic: ["ls"] → ["ls -la --color=auto | head -20"]
- File ops: ["touch file.txt"] → ["touch file.txt && ls -la file.txt"]
- Search: ["grep text"] → ["grep -r --color=auto 'text' . || echo 'Not found'"]
- Install: ["apt install pkg"] → ["sudo apt update && sudo apt install -y pkg"]
- Process: ["kill process"] → ["pgrep -f 'process' | xargs kill -9 2>/dev/null || echo 'Process not found'"]

Return ONLY improved JSON with the same structure. Focus on practical enhancements that increase reliability and usability.

Return ONLY a valid JSON object with the improved plan:
- "commands": array of optimized shell commands (strings)
- "purpose": refined description of the workflow
- "warnings": array of potential issues or additional safety notes

Do not include any other text, explanations, or formatting. Start with {{ and end with }}.
"""

    payload = {
        "model": "llama3.2:3b",
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload)
        response.raise_for_status()
        result = response.json()
        generated_text = result.get("response", "").strip()

        # Try to parse as JSON
        try:
            parsed = json.loads(generated_text)
            # Post-process commands to fix common issues
            parsed["commands"] = fix_command_issues(parsed["commands"], context)
            return json.dumps(parsed)
        except json.JSONDecodeError:
            # Return initial plan if creative solver fails
            return initial_plan_json
    except Exception as e:
        # Return initial plan with warning if creative solver fails
        try:
            plan = json.loads(initial_plan_json)
            if "warnings" not in plan:
                plan["warnings"] = []
            plan["warnings"].append(f"Creative solver failed: {str(e)}")
            return json.dumps(plan)
        except:
            return initial_plan_json

def plan_workflow(instruction, context, use_creative_solver=True):
    """
    Generate a workflow from natural language instruction using Ollama.
    Optionally use creative solver for better solutions.
    Returns JSON: {"commands": [...], "purpose": "...", "warnings": [...]}
    """
    # First, get initial plan
    initial_plan = generate_initial_plan(instruction, context)

    if not use_creative_solver:
        return initial_plan

    # Use creative solver to improve/refine the plan
    creative_plan = apply_creative_solver(instruction, context, initial_plan)

    # Return the better plan (creative solver's output)
    return creative_plan

def fix_command_issues(commands, context=None):
    """Fix common command generation issues and add improvements"""
    if context is None:
        context = {}
        
    fixed_commands = []
    for cmd in commands:
        original_cmd = cmd
        
        # Use the validator for corrections
        validation = validate_and_correct_command(cmd, context)
        if validation["corrected"] != cmd:
            cmd = validation["corrected"]
            print(f"Corrected command: {original_cmd} -> {cmd}")
        
        # Apply enhancements
        enhanced = enhance_command(cmd, context)
        if enhanced != cmd:
            cmd = enhanced
            print(f"Enhanced command: {original_cmd} -> {cmd}")
        
        # Legacy fixes as fallback
        # Fix: don't mkdir files with extensions
        if cmd.startswith("mkdir") and len(cmd.split()) > 1:
            parts = cmd.split()
            target = parts[-1]
            # Check if target looks like a file (has extension or specific patterns)
            if "." in target or ("/" not in target and len(target.split()) == 1 and not target.startswith("-")):
                # Convert mkdir to touch for file-like targets
                if "mkdir -p" in cmd:
                    cmd = cmd.replace("mkdir -p", "touch")
                else:
                    cmd = cmd.replace("mkdir", "touch", 1)
                print(f"Fixed command: {original_cmd} -> {cmd}")
        
        fixed_commands.append(cmd)
    return fixed_commands