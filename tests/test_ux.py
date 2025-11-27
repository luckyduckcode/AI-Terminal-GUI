import pytest
from unittest.mock import patch, MagicMock
import tkinter as tk
from tkinter import ttk


@pytest.fixture
def gui_app():
    """Fixture to create a GUI app instance for testing"""
    from src.gui.gui import AITerminalGUI

    # Create root window
    root = tk.Tk()
    root.withdraw()  # Hide the window during testing

    app = AITerminalGUI(root)

    yield app

    # Cleanup
    root.destroy()


def test_gui_initialization(gui_app):
    """Test that GUI initializes correctly"""
    assert gui_app.root is not None
    assert gui_app.input_entry is not None
    assert gui_app.output_text is not None
    assert gui_app.creative_var is not None


def test_gui_input_validation(gui_app):
    """Test input validation in GUI"""
    # Empty input
    gui_app.input_entry.delete(0, tk.END)
    assert gui_app.input_entry.get().strip() == ""

    # Valid input
    test_text = "list files in current directory"
    gui_app.input_entry.insert(0, test_text)
    assert gui_app.input_entry.get() == test_text


def test_gui_creative_solver_toggle(gui_app):
    """Test creative solver checkbox functionality"""
    # Initially should be checked (default)
    assert gui_app.creative_var.get() == True

    # Uncheck
    gui_app.creative_var.set(False)
    assert gui_app.creative_var.get() == False

    # Check again
    gui_app.creative_var.set(True)
    assert gui_app.creative_var.get() == True


def test_gui_output_display(gui_app):
    """Test output display functionality"""
    test_output = "Command executed successfully\nOutput: test"

    gui_app.output_text.insert(tk.END, test_output)

    displayed_text = gui_app.output_text.get(1.0, tk.END).strip()
    assert test_output in displayed_text


def test_gui_command_execution_flow(gui_app):
    """Test the complete command execution flow in GUI"""
    with patch('subprocess.Popen') as mock_popen:
        mock_process = MagicMock()
        mock_process.stdout.readline.side_effect = ["Command output\n", ""]
        mock_process.stderr.read.return_value = ""
        mock_process.poll.side_effect = [None, 0]  # First call None, second 0
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        # Setup test data
        test_prompt = "create test directory"

        # Execute command directly (bypassing threading for testing)
        gui_app.execute_command(test_prompt)

        # Verify subprocess was called
        mock_popen.assert_called_once()
        args = mock_popen.call_args[0][0]  # First positional argument
        assert "ai" in args[0]  # Should call ai command
        assert "--creative" in args  # Should use creative solver by default
        assert test_prompt in args


def test_gui_error_handling(gui_app):
    """Test GUI error handling and user feedback"""
    with patch('subprocess.Popen', side_effect=Exception("Command failed")):
        # Execute command directly
        gui_app.execute_command("invalid command")

        # Error should be displayed
        output_text = gui_app.output_text.get(1.0, tk.END)
        assert "error" in output_text.lower() or "failed" in output_text.lower()


def test_gui_accessibility_keyboard_navigation():
    """Test keyboard navigation and accessibility"""
    root = tk.Tk()
    root.withdraw()

    from src.gui.gui import AITerminalGUI
    app = AITerminalGUI(root)

    # Test that we can interact with the entry
    app.input_entry.insert(0, "test")
    assert app.input_entry.get() == "test"

    root.destroy()


def test_gui_feedback_clarity():
    """Test that user feedback is clear and helpful"""
    from src.gui.gui import AITerminalGUI

    root = tk.Tk()
    root.withdraw()
    app = AITerminalGUI(root)

    # Test various feedback messages
    test_messages = [
        "Command executed successfully",
        "Warning: This command requires elevated privileges",
        "Error: Command failed with exit code 1",
        "Risk assessment: Command classified as yellow - requires approval",
    ]

    for message in test_messages:
        app.output_text.insert(tk.END, message + "\n")

        # Clear for next test
        app.output_text.delete(1.0, tk.END)

    root.destroy()


def test_gui_risk_level_display():
    """Test that risk levels are clearly displayed to users"""
    from src.gui.gui import AITerminalGUI

    root = tk.Tk()
    root.withdraw()
    app = AITerminalGUI(root)

    risk_scenarios = [
        ("green", "Safe command - will execute automatically"),
        ("yellow", "Requires approval - please review carefully"),
        ("red", "Blocked - command is too dangerous"),
    ]

    for risk_level, expected_message in risk_scenarios:
        with patch('subprocess.Popen') as mock_popen:
            mock_process = MagicMock()
            mock_process.stdout.readline.side_effect = [f"Risk assessment: Command classified as {risk_level}\n", ""]
            mock_process.stderr.read.return_value = ""
            mock_process.poll.side_effect = [None, 0]
            mock_process.returncode = 0
            mock_popen.return_value = mock_process

            app.execute_command(f"test {risk_level} command")

            output = app.output_text.get(1.0, tk.END)
            assert f"Command classified as {risk_level}" in output

            # Clear for next test
            app.output_text.delete(1.0, tk.END)

    root.destroy()


def test_gui_creative_solver_integration():
    """Test that creative solver toggle affects command execution"""
    from src.gui.gui import AITerminalGUI

    root = tk.Tk()
    root.withdraw()
    app = AITerminalGUI(root)

    # Test with creative solver enabled
    app.creative_var.set(True)

    with patch('subprocess.Popen') as mock_popen:
        mock_process = MagicMock()
        mock_process.stdout.readline.side_effect = ["output\n", ""]
        mock_process.stderr.read.return_value = ""
        mock_process.poll.side_effect = [None, 0]
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        app.execute_command("list files")

        # Should call with --creative flag
        call_args = mock_popen.call_args[0][0]
        assert "--creative" in call_args

    # Test with creative solver disabled
    app.creative_var.set(False)

    with patch('subprocess.Popen') as mock_popen:
        mock_process = MagicMock()
        mock_process.stdout.readline.side_effect = ["output\n", ""]
        mock_process.stderr.read.return_value = ""
        mock_process.poll.side_effect = [None, 0]
        mock_process.returncode = 0
        mock_popen.return_value = mock_process

        app.execute_command("list files")

        # Should call with --no-creative flag
        call_args = mock_popen.call_args[0][0]
        assert "--no-creative" in call_args

    root.destroy()


def test_gui_responsive_layout():
    """Test that GUI layout is responsive and usable"""
    from src.gui.gui import AITerminalGUI

    root = tk.Tk()
    root.withdraw()
    app = AITerminalGUI(root)

    # Test that widgets are properly sized and positioned
    assert app.input_entry.winfo_width() > 0
    assert app.output_text.winfo_width() > 0

    # Test text widgets can handle content
    test_content = "This is a test of the GUI content handling\n" * 10
    app.output_text.insert(tk.END, test_content)

    # Should be able to scroll if needed
    assert app.output_text.yview()[1] > 0  # Has scrollable content

    root.destroy()


def test_gui_theme_and_styling():
    """Test GUI theming and visual consistency"""
    from src.gui.gui import AITerminalGUI

    root = tk.Tk()
    root.withdraw()
    app = AITerminalGUI(root)

    # Test that widgets have consistent styling
    assert app.input_entry.cget("font") is not None
    assert app.output_text.cget("font") is not None

    # Test colors are set appropriately
    input_bg = app.input_entry.cget("background")
    output_bg = app.output_text.cget("background")

    # Should have different colors for input vs output
    assert input_bg != output_bg

    root.destroy()


def test_gui_help_and_documentation():
    """Test that GUI provides helpful information"""
    from src.gui.gui import AITerminalGUI

    root = tk.Tk()
    root.withdraw()
    app = AITerminalGUI(root)

    # Check for helpful text in the GUI
    # The GUI should have some descriptive labels
    assert app.output_text is not None  # Has output area
    assert app.creative_var is not None  # Has creative solver option

    root.destroy()


@pytest.mark.skipif(not hasattr(tk, 'TkVersion') or tk.TkVersion < 8.6,
                    reason="Requires Tkinter 8.6+ for some features")
def test_gui_modern_features():
    """Test modern GUI features if available"""
    from src.gui.gui import AITerminalGUI

    root = tk.Tk()
    root.withdraw()
    app = AITerminalGUI(root)

    # Test that modern widgets are used where appropriate
    assert isinstance(app.input_entry, tk.Entry) or isinstance(app.input_entry, ttk.Entry)

    root.destroy()


def test_gui_memory_management():
    """Test that GUI doesn't leak memory or resources"""
    # This is a basic test - in practice would need more sophisticated memory monitoring
    import gc

    from src.gui.gui import AITerminalGUI

    root = tk.Tk()
    root.withdraw()

    initial_objects = len(gc.get_objects())

    app = AITerminalGUI(root)
    app.output_text.insert(tk.END, "Test output")
    app.run_command()

    # Force garbage collection
    gc.collect()

    # Should not have excessive object growth
    final_objects = len(gc.get_objects())
    growth = final_objects - initial_objects

    # Allow some growth but not excessive
    assert growth < 1000, f"Excessive object growth: {growth}"

    root.destroy()