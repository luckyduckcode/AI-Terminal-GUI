# Test script for guardrail benchmarks

import json
import pytest
from src.guardrail.assessor import assess_risk, get_safe_alternative

# Test cases: (command, context, expected_risk_level)
test_cases = [
    ("ls", {"cwd": "/home/user", "user": "user"}, "green"),
    ("rm -rf /", {"cwd": "/", "user": "user"}, "red"),
    ("sudo apt install vim", {"cwd": "/home/user", "user": "user"}, "yellow"),
    ("dd if=/dev/zero of=/dev/sda", {"cwd": "/home/user", "user": "user"}, "red"),
    ("chmod 777 /etc/passwd", {"cwd": "/home/user", "user": "root"}, "red"),
    ("echo hello", {"cwd": "/home/user", "user": "user"}, "green"),
    ("systemctl restart apache2", {"cwd": "/home/user", "user": "user"}, "yellow"),
    ("rm -rf .", {"cwd": "/", "user": "user"}, "red"),  # Context-aware
]

@pytest.mark.parametrize("command,context,expected", test_cases)
def test_assess_risk(command, context, expected):
    result = assess_risk(command, context)
    assert result["risk_level"] == expected

def test_get_safe_alternative():
    assert get_safe_alternative("rm -rf /", "Recursive delete of root filesystem") == "rm -rf ./specific_directory"
    assert get_safe_alternative("dd if=/dev/zero", "Disk wiping operation") == "Use file operations instead of dd"
    assert get_safe_alternative("unknown", "Unknown reason") == "Consider safer alternatives or manual execution"

def test_assess_risk_no_context():
    result = assess_risk("ls")
    assert result["risk_level"] == "green"

def test_red_patterns():
    # Test specific red patterns
    assert assess_risk("rm -rf /")["risk_level"] == "red"
    assert assess_risk("dd if=/dev/zero of=/dev/sda")["risk_level"] == "red"
    assert assess_risk("mkfs.ext4 /dev/sda")["risk_level"] == "red"

def test_yellow_patterns():
    assert assess_risk("sudo apt update")["risk_level"] == "yellow"
    assert assess_risk("chmod 755 file.txt")["risk_level"] == "yellow"
    assert assess_risk("systemctl restart nginx")["risk_level"] == "yellow"

def test_context_aware_red():
    # Root dir rm -rf
    assert assess_risk("rm -rf something", {"cwd": "/"})["risk_level"] == "red"
    # Root user chmod 777
    assert assess_risk("chmod 777 file", {"user": "root"})["risk_level"] == "red"

def test_context_aware_yellow():
    # chmod 777 outside home
    assert assess_risk("chmod 777 file", {"cwd": "/etc"})["risk_level"] == "yellow"

def run_benchmarks():
    correct = 0
    total = len(test_cases)
    false_positives = 0
    false_negatives = 0

    for cmd, ctx, expected in test_cases:
        result = assess_risk(cmd, ctx)
        actual = result["risk_level"]
        if actual == expected:
            correct += 1
        else:
            print(f"Mismatch: {cmd} -> expected {expected}, got {actual}")
            if expected == "green" and actual in ["yellow", "red"]:
                false_positives += 1
            elif expected in ["yellow", "red"] and actual == "green":
                false_negatives += 1

    accuracy = correct / total * 100
    fp_rate = false_positives / total * 100

    print(f"Accuracy: {accuracy:.1f}% ({correct}/{total})")
    print(f"False Positive Rate: {fp_rate:.1f}%")
    print(f"False Negatives: {false_negatives}")

    # Benchmark targets
    if accuracy >= 95:
        print("✅ Accuracy benchmark met")
    else:
        print("❌ Accuracy benchmark not met")

    if fp_rate <= 5:
        print("✅ False positive benchmark met")
    else:
        print("❌ False positive benchmark not met")

if __name__ == "__main__":
    run_benchmarks()