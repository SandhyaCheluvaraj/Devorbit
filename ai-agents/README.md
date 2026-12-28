
# DevOrbit - AI Agent Engine

**Knowledge Agent** · [Open the RAG guide](knowledge-guide.html) in a browser for a walkthrough, retrieval details, configuration and API examples.

## Overview

DevOrbit AI Agent Engine is a Python-based framework for building and experimenting with tool-using AI agents.

The engine supports:
- A free, rule-based Mock Provider
- An OpenAI Cloud Provider
- Runtime provider selection
- Tool execution and multi-step agent workflows
- An interactive command-line interface (CLI)
- Automated unit and integration tests

The engine is being developed as the AI foundation for DevOrbit's AI Lab, Learning Platform, and Developer Workbench.

## Architecture

```text
User
  |
Interactive CLI (main.py)
  |
Configuration Loader
  |
Provider Factory
  |
Agent Execution Loop
  |
  +-- Mock Provider
  |
  +-- OpenAI Provider
  |
Tool Registry
  |
  +-- Calculator
  |
  +-- Text Analyzer
  |
Tool Result -> Provider -> Final Response
```

## Project Structure

```text
ai-agents/
├── agents/
│   ├── agent.py
│   └── models.py
├── providers/
│   ├── base.py
│   ├── mock_provider.py
│   ├── openai_provider.py
│   └── factory.py
├── tools/
│   ├── calculator.py
│   ├── text_analyzer.py
│   └── registry.py
├── tests/
│   ├── test_agent.py
│   ├── test_models.py
│   ├── test_config.py
│   ├── test_openai_provider.py
│   ├── test_openai_agent_integration.py
│   ├── test_provider_factory.py
│   ├── test_cli.py
│   └── test_app_integration.py
├── config.py
├── main.py
├── .env.example
└── README.md
```

## Requirements

- Python 3.12
- Python dependencies including:
  - openai
  - python-dotenv
  - pytest (for testing)

Install the project's dependencies using its configured dependency-management method.

## Configuration

DevOrbit supports two AI providers.

### Mock Provider

The Mock Provider runs locally without a paid API or local LLM.

Configure your `.env` file:

```env
AI_PROVIDER=mock
AI_MODEL=mock-model
```

No API key is required.

### OpenAI Provider

Configure your `.env` file:

```env
AI_PROVIDER=openai
AI_MODEL=gpt-4o-mini
AI_API_KEY=your-api-key
```

The OpenAI Provider requires a valid API key and may incur API usage charges.

Never commit your real `.env` file or API credentials to Git.

## Running the Application

From the `ai-agents` directory:

```powershell
python main.py
```

The interactive CLI displays the active provider and accepts user requests.

Example using the Mock Provider:

```text
Welcome to DevOrbit AI Agent!
Active provider: mock

You: 25 + 35
Agent: 60.0

You: analyze: DevOrbit is my AI workspace.
Agent: {'word_count': 5, 'character_count': 28, 'sentence_count': 1}

You: exit
Goodbye!
```

The Mock Provider supports predefined calculation and text-analysis patterns. The OpenAI Provider uses a cloud language model to interpret requests and select available tools.

## Running Tests

Run the complete automated test suite:

```powershell
python -m pytest -q
```

Run integration tests only:

```powershell
python -m pytest tests/test_app_integration.py tests/test_openai_agent_integration.py -v
```

Tests use mocked OpenAI responses and do not require live API calls.

## Current Capabilities

- Common provider interface
- Mock and OpenAI providers
- Environment-based provider configuration
- Provider factory
- Structured tool calls and final responses
- Calculator and Text Analyzer tools
- Multi-step agent execution
- Maximum execution step limit
- Tool error handling
- Interactive CLI
- Automated unit and integration tests

## Known Limitations

- No persistent conversation memory between CLI requests
- No multi-agent orchestration
- No external tool execution sandbox
- The Knowledge Agent UI is available at `/agents/knowledge` and searches one source per question.
- Live OpenAI API behavior has not yet been verified end-to-end

## Roadmap

1. Complete AI Agent integration validation
2. Integrate the agent engine with DevOrbit AI Lab
3. Add agent state and conversation memory
4. Add evaluation and observability
5. Develop AI-assisted learning experiences
6. Expand developer tools and AI workflows
