# Changelog

All notable changes to AI-Terminal will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.0] - 2025-11-26

### Added
- **RAG (Retrieval-Augmented Generation) System**:
  - Man page indexing for 70+ common Linux commands
  - Smart documentation retrieval for enhanced command accuracy
  - Offline knowledge base for improved AI planning
  - `--index-man` CLI flag for building knowledge base
- **Enhanced Context Awareness**:
  - Shell history integration (last 10 commands)
  - Environment variable context (PATH, HOME, USER, SHELL, LANG)
  - Comprehensive OS and user detection
  - Rich contextual information for AI planning
- **Advanced Command Processing**:
  - Command validation and typo correction
  - Smart command enhancement (colors, safety checks, error handling)
  - Automatic command optimization and improvement
  - Path validation and safety checks
- **Improved Error Handling & Reliability**:
  - Retry logic for failed API calls (up to 3 attempts)
  - Enhanced execution feedback with detailed status messages
  - Graceful degradation with fallback mechanisms
  - Better exception handling throughout the system
- **Enhanced Safety Features**:
  - Context-aware risk assessment improvements
  - Automatic correction of dangerous command patterns
  - Path safety validation and root operation prevention
  - Enhanced guardrail rules with better pattern matching

### Changed
- Updated AI planning prompts to include RAG documentation
- Enhanced command post-processing with validation and enhancement
- Improved context gathering in CLI with history and environment data
- Updated test suite to accommodate enhanced command processing
- Better error messages and user feedback throughout the system

### Fixed
- Command enhancement conflicts in test expectations
- Import issues and module dependencies
- GUI test mocking for subprocess operations
- Integration test context handling
- Various edge cases in command processing and validation

### Performance
- Optimized man page indexing with caching
- Improved command processing speed with smart enhancements
- Better memory usage in RAG operations
- Enhanced test execution times

## [1.1.0] - 2025-11-26

### Added
- **Enhanced GUI User Experience**:
  - Real-time command output streaming for immediate feedback
  - Color-coded terminal output (errors in red, warnings in orange, success in green, info in blue)
  - Status bar showing execution progress ("Ready", "Executing...")
  - Menu bar with File → Exit and Help → About
  - Keyboard shortcut (Ctrl+Q) for quick exit
  - Explicit Exit button for better accessibility
  - Welcome message with feature overview
- **Improved Podman Management**:
  - Enhanced PodmanManager class for dynamic container selection
  - Better resource management with hardware integration
  - Advanced security profiles and volume mounting
  - Container lifecycle management and monitoring
- **Better Terminal Feedback**:
  - Live updates during AI planning, risk assessment, and execution phases
  - Visual indicators for different command stages
  - Improved error handling and user notifications

### Changed
- Updated GUI to use subprocess.Popen for real-time output streaming
- Enhanced test suite to support new GUI features and feedback mechanisms
- Improved documentation with detailed GUI feature descriptions

### Fixed
- GUI responsiveness during long-running commands
- Better handling of subprocess output and errors
- Updated test mocks for new execution flow

## [1.0.0] - 2025-11-01

### Added
- Initial release of AI-Terminal
- Natural language command interpretation
- Safety guardrails with risk assessment
- Sandbox execution modes (conservative, hybrid, experimental)
- Hardware-aware resource configuration
- Resource monitoring dashboard
- Basic GUI with command input and output display
- CLI interface for terminal usage
- Podman and Bubblewrap integration for isolation
- AI planning and execution workflow
- Comprehensive test suite

### Security
- Command risk classification (red/yellow/green)
- Sandboxed execution environments
- User approval workflow for dangerous commands