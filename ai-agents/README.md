# DevOrbit — AI Engineering & Developer Workspace

> A continuously evolving personal project for exploring, building and experimenting with AI engineering, intelligent applications and modern software architectures.

## Overview

DevOrbit is an independent AI engineering platform that brings together tool-using AI agents, Retrieval-Augmented Generation (RAG), computational statistics, machine learning and developer tools within a unified workspace.

The project is designed as a long-term hands-on learning and experimentation environment. It evolves alongside my technical expertise, incorporating new technologies, architectural patterns and engineering practices over time.

## Platform Modules

| Module | Purpose | Status |
| --- | --- | --- |
| AI Agent Engine | Provider abstraction, tool calling and multi-step agent execution | Implemented |
| Knowledge Agent / AI Notes | Document ingestion, semantic retrieval and document Q&A | Implemented |
| StatForge | Computational statistics and analytical workflows | Implemented |
| Prediction Playground | Machine learning experimentation and predictive analytics | Implemented |
| Research Copilot | LangGraph-based orchestration of research applications | In development |
| Learning Platform & Developer Workbench | Learning resources and developer productivity tools | Evolving |

## Architecture

```mermaid
flowchart TD
    UI[DevOrbit Workspace - React and TypeScript]
    UI --> API[FastAPI Backend]
    API --> AE[AI Agent Engine]
    API --> RC[Research Copilot - In Development]
    AE --> PF[Provider Abstraction]
    AE --> TR[Tool Registry]
    RC -.-> KN[Knowledge Agent / AI Notes]
    RC -.-> ST[StatForge]
    RC -.-> PP[Prediction Playground]
    KN --> DB[Qdrant Vector Store]
    KN --> DI[Document Ingestion and Embeddings]
    PP --> ML[Machine Learning Pipelines]
```

The diagram represents the platform's evolving architecture. Dashed connections indicate planned or ongoing Research Copilot integrations.

## Core Capabilities

### AI Agent Engine

- Common provider interface with runtime provider selection.
- Rule-based Mock Provider and OpenAI Cloud Provider.
- Structured tool calls, tool registry and multi-step execution.
- Execution limits and tool error handling.
- Interactive CLI and automated unit and integration tests.

### Knowledge Agent & AI Notes

- Document ingestion and processing using Docling.
- Semantic retrieval using sentence-transformer embeddings and Qdrant.
- RAG-based document question answering.
- Knowledge Agent interface at `/agents/knowledge`.
- [Knowledge Agent RAG guide](knowledge-guide.html) covering retrieval, configuration and API examples.

### StatForge

- Computational statistics and data analysis workflows.
- A dedicated application for exploring analytical capabilities.

### Prediction Playground

- Exploratory data analysis and preprocessing.
- Model training, comparison and evaluation.
- Automated ML experimentation and model leaderboards.
- SHAP-based explainability, SMOTE and time-series splitting.
- Model export capabilities.

### Research Copilot — In Development

A unified research assistant designed to connect document intelligence, computational statistics and predictive analytics through LangGraph.

Development focuses on:

- State-driven agent workflows and conditional routing.
- Modular graph and subgraph design.
- Intelligent tool selection and application integration.
- Checkpointing, failure recovery and human-in-the-loop workflows.

The complete cross-application orchestration is not yet finished.

## Technology Stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, shadcn/ui |
| Backend | Python 3.12, FastAPI, Pydantic |
| AI & orchestration | LangChain, LangGraph, OpenAI, Groq |
| Retrieval | Qdrant, Sentence Transformers, all-MiniLM-L6-v2 |
| Document processing | Docling, Pandas |
| Machine learning | Scikit-learn, XGBoost, SHAP |
| Application development | Streamlit, Docker, Git |
| Testing | pytest, mocked provider responses |

Technologies are used across different modules; not every component uses the entire stack.

## Getting Started

### Prerequisites

- Python 3.12
- Node.js and npm for the frontend
- Docker and Docker Compose for containerized services where applicable
- Provider API credentials for cloud LLM functionality

Install dependencies using the configuration and dependency files for the relevant application. Individual modules may require separate environments and startup commands.

### Run the AI Agent Engine

From the repository root:

```bash
cd ai-agents
```

Create a `.env` file using the provided `.env.example` as a reference.

For local experimentation without paid API access:

```env
AI_PROVIDER=mock
AI_MODEL=mock-model
```

For OpenAI integration:

```env
AI_PROVIDER=openai
AI_MODEL=gpt-4o-mini
AI_API_KEY=your-api-key
```

Start the interactive agent:

```bash
python main.py
```

Example:

```text
Welcome to DevOrbit AI Agent!
Active provider: mock

You: 25 + 35
Agent: 60.0

You: exit
Goodbye!
```

### Run Agent Engine Tests

From the `ai-agents` directory:

```bash
python -m pytest -q
```

Integration tests:

```bash
python -m pytest tests/test_app_integration.py tests/test_openai_agent_integration.py -v
```

These tests use mocked OpenAI responses and do not require live API calls.

## Engineering Principles

- Modular and reusable components.
- Separation of application logic, model providers and tool execution.
- Structured interfaces and predictable workflows.
- Incremental development and automated testing.
- Secure credential management.
- Continuous experimentation and architectural improvement.

## Roadmap

- [ ] Complete Research Copilot and cross-application orchestration.
- [ ] Expand advanced RAG and retrieval optimization.
- [ ] Introduce systematic AI evaluation and regression testing.
- [ ] Implement AI observability, tracing and cost monitoring.
- [ ] Strengthen AI security, guardrails and governance.
- [ ] Explore distributed systems and cloud-native architectures.
- [ ] Expand CI/CD, infrastructure automation and MLOps.
- [ ] Develop additional AI-assisted learning and developer workflows.

## Current Limitations

DevOrbit is an active personal engineering project, not a production-ready commercial platform. Some modules remain experimental, and cross-application orchestration is still being developed. The original CLI engine does not provide persistent conversation memory between requests or an external tool execution sandbox. Live provider behavior and production-scale reliability require further validation.

## Security

Never commit real `.env` files, API keys, passwords or confidential datasets. Use environment variables and example configuration files for local setup.

## Long-Term Vision

DevOrbit is not intended to be a fixed-scope project. It is my personal engineering workspace for transforming technical learning into practical implementations.

As my expertise grows, DevOrbit will continue to evolve into a more capable, scalable and architecturally mature platform, incorporating advances in AI engineering, backend systems, cloud infrastructure and software development practices.

---

**DevOrbit — Learn. Experiment. Build. Evolve.**
