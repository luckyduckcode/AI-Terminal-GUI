# AI-Terminal

An AI-enhanced Linux terminal with safety guardrails and natural language command interpretation.

[![Version](https://img.shields.io/badge/version-1.2.0-blue.svg)](https://github.com/yourusername/ai-terminal)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- **Natural Language Commands**: Convert plain English instructions into shell commands
- **Safety Guardrails**: Automatic risk assessment with red/yellow/green classification
- **Sandbox Execution**: Run commands in isolated environments (Podman containers or Bubblewrap)
- **Hardware-Aware Scaling**: Automatically configure based on system capabilities
- **Resource Monitoring**: Real-time tracking of system and AI-Terminal processes
- **Enhanced GUI**: User-friendly graphical interface with real-time feedback, color-coded output, and intuitive controls
- **Multiple Operation Modes**: Conservative, hybrid, and experimental modes
- **Live Terminal Feedback**: See command execution progress in real-time with visual status indicators
- **RAG-Powered Command Knowledge**: Integrated man page indexing for accurate command suggestions and documentation
- **Advanced Context Awareness**: Shell history, environment variables, and comprehensive system information
- **Smart Command Enhancement**: Automatic validation, correction, and optimization of generated commands
- **Enhanced Reliability**: Retry logic, graceful error handling, and fallback mechanisms

## Quick Start - GUI AppImage (Easiest!)

### One-Click Setup
```bash
# Download and run the setup script
wget https://raw.githubusercontent.com/yourusername/ai-terminal/main/setup-gui.sh
chmod +x setup-gui.sh
./setup-gui.sh
```

This creates:
- ✅ Executable GUI AppImage
- ✅ Desktop shortcut (double-click to launch)
- ✅ Easy launcher script

### Manual Setup
```bash
# Download the GUI AppImage
wget https://github.com/yourusername/ai-terminal/releases/download/v1.0.0/AI-Terminal-GUI.AppImage
chmod +x AI-Terminal-GUI.AppImage

# Launch the GUI
./AI-Terminal-GUI.AppImage
```

## Other Installation Methods

### Debian/Ubuntu (.deb package)
```bash
# One-line easy install
curl -fsSL https://raw.githubusercontent.com/yourusername/ai-terminal/main/install.sh | bash
```

### From PyPI
```bash
pip install ai-terminal
```

### From Source
```bash
git clone https://github.com/yourusername/ai-terminal.git
cd ai-terminal
pip install .
```

### From PyPI
```bash
pip install ai-terminal
```

### From Source
```bash
git clone https://github.com/yourusername/ai-terminal.git
cd ai-terminal
pip install .
```

## Usage

### Command Line Interface
```bash
ai "list all files in current directory"
ai "show system information"
ai "create a new directory called test"
ai --index-man  # Index man pages for improved command suggestions (run once)
ai --creative   # Use creative solver for better solutions (default)
ai --no-creative # Disable creative solver for faster execution
```

### Resource Monitor
```bash
ai-monitor
```

### Graphical User Interface
```bash
ai-gui
```

The GUI provides:
- **Real-time command execution** with live output streaming
- **Color-coded feedback** (errors in red, warnings in orange, success in green)
- **Status indicators** showing execution progress
- **Intuitive controls** with menu bar, exit button, and keyboard shortcuts
- **Theme support** (light/dark modes)
- **Mode selection** for different isolation levels
- **Creative solver toggle** for enhanced AI processing

## Requirements

- Python 3.8+
- Podman (for experimental mode)
- Ollama with Llama 3.2 3B model (optional, falls back to basic parsing)
- Linux man pages (automatically indexed for RAG)

## Safety

AI-Terminal includes comprehensive safety measures:
- Command risk assessment before execution
- Sandboxed execution environments
- User approval for potentially dangerous commands
- Context-aware security rules

## License

MIT License

---

**Changelog**: See [CHANGELOG.md](CHANGELOG.md) for detailed version history.