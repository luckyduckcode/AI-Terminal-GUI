import tkinter as tk
import pytest
from unittest.mock import patch, MagicMock
from src.gui.gui import AITerminalGUI

def test_load_config():
    # Test without GUI
    config = AITerminalGUI.load_config(None)
    assert config["theme"] == "dark"
    assert config["font"] == ("Courier", 10)

@patch('tkinter.Tk')
def test_init(mock_tk):
    mock_root = MagicMock()
    mock_tk.return_value = mock_root

    with patch.object(AITerminalGUI, 'load_config', return_value={"theme": "light", "font": ("Arial", 12)}), \
         patch.object(AITerminalGUI, 'apply_theme'), \
         patch.object(AITerminalGUI, 'create_widgets'):

        app = AITerminalGUI(mock_root)

        mock_root.title.assert_called_with("AI-Terminal GUI")
        mock_root.geometry.assert_called_with("800x600")
        assert app.config == {"theme": "light", "font": ("Arial", 12)}

@patch('tkinter.Tk')
@patch('tkinter.ttk.Style')
def test_apply_theme_dark(mock_style, mock_tk):
    mock_root = MagicMock()
    mock_tk.return_value = mock_root
    mock_style_instance = MagicMock()
    mock_style.return_value = mock_style_instance

    app = AITerminalGUI.__new__(AITerminalGUI)  # Create without __init__
    app.root = mock_root
    app.config = {"theme": "dark"}

    app.apply_theme()

    mock_root.configure.assert_called_with(bg="#2e2e2e")
    mock_style_instance.configure.assert_called()

@patch('tkinter.Tk')
@patch('tkinter.ttk.Style')
def test_apply_theme_light(mock_style, mock_tk):
    mock_root = MagicMock()
    mock_tk.return_value = mock_root

    app = AITerminalGUI.__new__(AITerminalGUI)
    app.root = mock_root
    app.config = {"theme": "light"}

    app.apply_theme()

    mock_root.configure.assert_called_with(bg="white")

@patch('tkinter.Tk')
@patch('subprocess.Popen')
@patch('os.path.dirname')
@patch('os.path.abspath')
@patch('os.path.join')
@patch('os.path.exists')
def test_execute_command(mock_exists, mock_join, mock_abspath, mock_dirname, mock_popen, mock_tk):
    mock_root = MagicMock()
    mock_tk.return_value = mock_tk

    # Create app without calling __init__ to avoid tkinter setup
    app = AITerminalGUI.__new__(AITerminalGUI)
    app.output_text = MagicMock()
    app.status_label = MagicMock()
    app.creative_var = MagicMock()
    app.creative_var.get.return_value = True
    app.root = mock_root

    mock_exists.return_value = False  # No paths exist, fallback to "ai"
    mock_process = MagicMock()
    mock_process.stdout.readline.side_effect = ["output\n", ""]
    mock_process.stderr.read.return_value = "error"
    mock_process.poll.side_effect = [None, 0]
    mock_process.returncode = 0
    mock_popen.return_value = mock_process

    app.execute_command("test instruction")

    mock_popen.assert_called_once()
    args = mock_popen.call_args[0][0]
    assert args[0] == "ai"
    assert "--creative" in args
    assert "test instruction" in args

    app.output_text.insert.assert_called()