
# DevOrbit — AI Agent Engine

## Overview

DevOrbit AI Agent Engine is a Python-based framework for experimenting with tool-using AI agents.

The first implementation uses a rule-based mock provider, allowing development without paid AI APIs or local LLM inference.

## Architecture

User Request
    ↓
Agent Execution Loop
    ↓
Mock Provider
    ↓
Tool Registry
    ├── Calculator
    └── Text Analyzer
    ↓
Tool Result
    ↓
Mock Provider
    ↓
Final Response

## Project Structure

- `agents/agent.py` — Agent execution loop
- `providers/mock_provider.py` — Simulated AI decisions
- `tools/registry.py` — Tool registration and execution
- `tools/calculator.py` — Arithmetic operations
- `tools/text_analyzer.py` — Text statistics
- `tests/test_agent.py` — Automated unit tests
- `main.py` — Application entry point

## Requirements

- Python 3.12
- No external dependencies for the initial implementation

## Run

From the `ai-agents` directory:

```powershell
python main.py
```

## Tests

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

## Current Capabilities

- Two registered tools
- Rule-based tool selection
- Tool execution and result handling
- Basic error handling
- Maximum execution step limit
- Automated tests

## Limitations

- No real LLM integration yet
- No natural-language understanding beyond predefined patterns
- No persistent memory
- No RAG or multi-agent orchestration
- No external tool execution sandbox

## Roadmap

1. Cloud LLM integration
2. Structured tool calling
3. Agent state and memory
4. RAG
5. Agent evaluation and observability
6. Integration with DevOrbit AI Lab
