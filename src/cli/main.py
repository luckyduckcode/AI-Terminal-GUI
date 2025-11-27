# CLI entry point for AI-Terminal

import argparse
import sys
import os
import json

from ai_planning.planner import plan_workflow
from guardrail.assessor import assess_risk
from executor.handler import execute_workflow
from config.hardware import get_setting

def main():
    parser = argparse.ArgumentParser(description="AI-enhanced Linux terminal")
    parser.add_argument("instruction", nargs="+", help="Natural language instruction")
    parser.add_argument("--creative", action="store_true", default=True,
                       help="Use creative solver for better solutions (default: enabled)")
    parser.add_argument("--index-man", action="store_true",
                       help="Index man pages for RAG (run once to build knowledge base)")
    parser.add_argument("--no-creative", action="store_true",
                       help="Disable creative solver for faster execution")
    args = parser.parse_args()

    # Handle man page indexing
    if args.index_man:
        print("Indexing man pages for RAG system...")
        from ai_planning.man_indexer import get_man_indexer
        indexer = get_man_indexer()
        indexer.index_common_commands()
        print("Man page indexing complete!")
        return

    # Handle conflicting flags
    use_creative = args.creative and not args.no_creative

    instruction = " ".join(args.instruction)
    print(f"Received instruction: {instruction}")

    # Gather context
    cwd = os.getcwd()
    # Detect OS
    try:
        with open('/etc/os-release', 'r') as f:
            for line in f:
                if line.startswith('ID='):
                    os_id = line.split('=')[1].strip().strip('"')
                    break
            else:
                os_id = 'linux'
    except:
        os_id = 'linux'
    # Detect user
    import pwd
    user = pwd.getpwuid(os.getuid()).pw_name
    
    # Get shell history (last 10 commands)
    history = []
    try:
        histfile = os.path.expanduser('~/.bash_history')
        if os.path.exists(histfile):
            with open(histfile, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()[-10:]  # Last 10 commands
                history = [line.strip() for line in lines if line.strip()]
    except:
        pass
    
    # Get environment variables
    env_vars = {k: v for k, v in os.environ.items() if k in ['PATH', 'HOME', 'USER', 'SHELL', 'LANG']}
    
    context = {
        "cwd": cwd,
        "os": os_id,
        "user": user,
        "history": history,
        "env": env_vars
    }
    print(f"Context: {context}")

    # AI Planning
    plan_json = plan_workflow(instruction, context, use_creative_solver=use_creative)
    workflow = json.loads(plan_json)
    print(f"Planned workflow: {workflow}")

    # Guardrail Appraisal
    risk_assessments = []
    for cmd in workflow["commands"]:
        risk = assess_risk(cmd, context)
        risk_assessments.append(risk)

    # Get mode from hardware config
    mode = get_setting("mode") or "experimental"

    # Execution
    execute_workflow(workflow, risk_assessments, mode)

if __name__ == "__main__":
    main()