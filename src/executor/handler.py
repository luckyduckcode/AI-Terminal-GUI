# Executor module

from sandbox.runner import run_in_sandbox

def execute_command(command, context=None, mode='experimental'):
    """
    Execute a single command with error handling.
    Used for testing purposes.
    """
    try:
        stdout, stderr, returncode = run_in_sandbox(command, mode)
        return {
            "success": returncode == 0,
            "stdout": stdout,
            "stderr": stderr,
            "returncode": returncode
        }
    except Exception as e:
        return {
            "success": False,
            "stdout": "",
            "stderr": str(e),
            "returncode": -1
        }

def execute_workflow(workflow, risk_assessments, mode='experimental'):
    """
    Execute the workflow based on risk levels with enhanced error handling.
    """
    commands = workflow["commands"]
    results = []
    
    for i, cmd in enumerate(commands):
        risk = risk_assessments[i]
        print(f"\nCommand {i+1}/{len(commands)}: {cmd}")
        print(f"Risk: {risk['risk_level']} - {risk['explanation']}")
        
        if risk['risk_level'] == 'red':
            print("❌ Blocked. Run manually if needed.")
            results.append({"command": cmd, "status": "blocked", "output": "", "error": risk['explanation']})
            continue
            
        elif risk['risk_level'] == 'yellow':
            # Ask for approval
            response = input("Approve this command? (y/n): ").strip().lower()
            if response != 'y':
                print("⏭️  Skipped.")
                results.append({"command": cmd, "status": "skipped", "output": "", "error": "User declined"})
                continue
        
        # Green or approved yellow: execute with retry
        max_retries = 1  # Retry once on failure
        for attempt in range(max_retries + 1):
            try:
                print(f"🔄 Executing (attempt {attempt + 1})...")
                stdout, stderr, code = run_in_sandbox(cmd, mode)
                
                if code == 0:
                    print("✅ Success")
                    if stdout:
                        print(f"Output: {stdout[:500]}{'...' if len(stdout) > 500 else ''}")
                    results.append({"command": cmd, "status": "success", "output": stdout, "error": stderr})
                    break
                else:
                    print(f"❌ Failed (exit code {code})")
                    if stderr:
                        print(f"Error: {stderr[:500]}{'...' if len(stderr) > 500 else ''}")
                    
                    if attempt < max_retries:
                        print("🔄 Retrying...")
                        continue
                    else:
                        results.append({"command": cmd, "status": "failed", "output": stdout, "error": stderr})
                        
            except Exception as e:
                print(f"❌ Exception: {str(e)}")
                if attempt < max_retries:
                    print("🔄 Retrying...")
                    continue
                else:
                    results.append({"command": cmd, "status": "error", "output": "", "error": str(e)})
    
    # Summary
    successful = sum(1 for r in results if r['status'] == 'success')
    print(f"\n📊 Summary: {successful}/{len(commands)} commands succeeded")
    
    return results