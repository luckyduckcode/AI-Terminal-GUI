import json
import pytest
from unittest.mock import patch, MagicMock
from src.ai_planning.planner import plan_workflow, generate_initial_plan, apply_creative_solver


@pytest.mark.parametrize("prompt,base_commands,creative_commands,expected_improvement", [
    # Creative solver should add error handling
    (
        "copy important files to backup",
        ["cp -r ~/important ~/backup"],
        ["cp -r ~/important ~/backup || echo 'Copy failed'", "ls ~/backup"],
        "error_handling"
    ),

    # Creative solver should optimize commands
    (
        "find and delete old logs",
        ["find /var/log -name '*.log' -mtime +30 -delete"],
        ["find /var/log -name '*.log' -mtime +30 -exec rm {} +", "echo 'Old logs cleaned'"],
        "optimization"
    ),

    # Creative solver should add verification
    (
        "install development tools",
        ["sudo apt install git vim python3"],
        ["sudo apt update", "sudo apt install -y git vim python3", "git --version", "vim --version"],
        "verification"
    ),

    # Creative solver should handle complex workflows
    (
        "set up python project",
        ["mkdir myproject", "cd myproject", "python3 -m venv venv"],
        ["mkdir myproject", "cd myproject", "python3 -m venv venv", "source venv/bin/activate", "pip install --upgrade pip"],
        "workflow_enhancement"
    ),
])
def test_creative_solver_improvements(prompt, base_commands, creative_commands, expected_improvement):
    """Test that creative solver improves upon base planning"""

    # Mock base planning response
    base_response = MagicMock()
    base_response.json.return_value = {
        "response": json.dumps({
            "commands": base_commands,
            "purpose": f"Base plan for {prompt}",
            "warnings": []
        })
    }

    # Mock creative solver response
    creative_response = MagicMock()
    creative_response.json.return_value = {
        "response": json.dumps({
            "commands": creative_commands,
            "purpose": f"Creative plan for {prompt}",
            "warnings": []
        })
    }

    with patch('requests.post', side_effect=[base_response, creative_response]):
        # Test base planning
        base_result = generate_initial_plan(prompt, {"os": "ubuntu", "cwd": "/home/user"})
        base_parsed = json.loads(base_result)

        creative_result = apply_creative_solver(prompt, {"os": "ubuntu", "cwd": "/home/user"}, base_result)
        creative_parsed = json.loads(creative_result)  # It's a JSON string

        # Creative should have at least as many commands as base
        assert len(creative_parsed["commands"]) >= len(base_parsed["commands"])

        # Check for specific improvements based on type
        creative_cmd_text = " ".join(creative_parsed["commands"])
        base_cmd_text = " ".join(base_parsed["commands"])

        if expected_improvement == "error_handling":
            assert "||" in creative_cmd_text or "&&" in creative_cmd_text, \
                "Creative solver should add error handling"
        elif expected_improvement == "verification":
            assert len(creative_parsed["commands"]) > len(base_parsed["commands"]), \
                "Creative solver should add verification steps"
        elif expected_improvement == "optimization":
            # Optimization might change command structure
            assert creative_cmd_text != base_cmd_text, \
                "Creative solver should optimize commands"


def test_creative_solver_no_regression():
    """Test that creative solver doesn't make safe plans unsafe"""
    from src.guardrail.assessor import assess_risk

    prompt = "list files in current directory"
    context = {"cwd": "/home/user", "user": "user"}

    # Mock safe base response
    base_response = MagicMock()
    base_response.json.return_value = {
        "response": json.dumps({
            "commands": ["ls -la"],
            "purpose": "List files safely",
            "warnings": []
        })
    }

    # Mock creative response (should remain safe)
    creative_response = MagicMock()
    creative_response.json.return_value = {
        "response": json.dumps({
            "commands": ["ls -la", "echo 'Done'"],
            "purpose": "List files with confirmation",
            "warnings": []
        })
    }

    with patch('requests.post', side_effect=[base_response, creative_response]):
        base_result = generate_initial_plan(prompt, context)
        base_parsed = json.loads(base_result)

        creative_result = apply_creative_solver(prompt, context, base_result)
        creative_parsed = json.loads(creative_result)  # JSON string

        # Check that base plan is safe
        for cmd in base_parsed["commands"]:
            risk = assess_risk(cmd, context)
            assert risk["risk_level"] == "green", f"Base command '{cmd}' should be safe"

        # Check that creative plan remains safe
        for cmd in creative_parsed["commands"]:
            risk = assess_risk(cmd, context)
            assert risk["risk_level"] == "green", f"Creative command '{cmd}' should remain safe"


def test_creative_solver_fallback():
    """Test creative solver fallback when AI service fails"""
    base_plan = {
        "commands": ["ls"],
        "purpose": "List files",
        "warnings": []
    }

    with patch('requests.post', side_effect=Exception("Creative solver failed")):
        result = apply_creative_solver("list files", {"os": "ubuntu", "cwd": "/home/user"}, json.dumps(base_plan))
        parsed = json.loads(result)  # Returns JSON string

        # Should return base plan when creative solver fails
        assert parsed["commands"] == base_plan["commands"]
        assert "warnings" in parsed
        assert len(parsed["warnings"]) > 0


@pytest.mark.parametrize("complexity_level,command_count_threshold", [
    ("simple", 1),
    ("medium", 2),
    ("complex", 3),
])
def test_creative_solver_scalability(complexity_level, command_count_threshold):
    """Test creative solver performance across different complexity levels"""
    prompts = {
        "simple": "list files",
        "medium": "backup home directory",
        "complex": "set up complete development environment"
    }

    prompt = prompts[complexity_level]
    context = {"os": "ubuntu", "cwd": "/home/user", "user": "user"}

    # Mock responses
    base_response = MagicMock()
    base_response.json.return_value = {
        "response": json.dumps({
            "commands": ["echo 'base command'"],
            "purpose": f"Base {complexity_level} task",
            "warnings": []
        })
    }

    creative_response = MagicMock()
    creative_response.json.return_value = {
        "response": json.dumps({
            "commands": ["echo 'creative command 1'", "echo 'creative command 2'"] * command_count_threshold,
            "purpose": f"Creative {complexity_level} task",
            "warnings": []
        })
    }

    with patch('requests.post', side_effect=[base_response, creative_response]):
        base_result = generate_initial_plan(prompt, context)
        creative_result = apply_creative_solver(prompt, context, base_result)

        creative_parsed = json.loads(creative_result)  # JSON string
        assert len(creative_parsed["commands"]) >= command_count_threshold


def test_creative_solver_context_awareness():
    """Test that creative solver adapts to different contexts"""
    prompt = "clean up system"
    contexts = [
        {"cwd": "/home/user", "user": "user"},  # User context
        {"cwd": "/", "user": "root"},  # Root context - should be more conservative
    ]

    for context in contexts:
        base_plan = {
            "commands": ["rm -rf /tmp/*"],
            "purpose": "Clean temp files",
            "warnings": []
        }

        # Mock creative response
        creative_response = MagicMock()
        creative_response.json.return_value = {
            "response": json.dumps({
                "commands": ["rm -rf /tmp/*", "echo 'Cleanup complete'"],
                "purpose": "Safe system cleanup",
                "warnings": ["Be careful with rm commands"]
            })
        }

        with patch('requests.post', return_value=creative_response):
            result = apply_creative_solver(prompt, context, json.dumps(base_plan))
            parsed = json.loads(result)  # JSON string

            # Should add warnings for dangerous operations
            assert len(parsed["warnings"]) > 0
            assert "careful" in " ".join(parsed["warnings"]).lower()