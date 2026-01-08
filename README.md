# ADK Agent Builder

A sophisticated multi-agent system built on Google's [Agent Development Kit (ADK)](https://google.github.io/adk-docs/) that helps developers create other ADK-based agents. The system follows a structured workflow that generates **pseudocode and flowcharts** before implementation, requiring **user approval** at key checkpoints.

## Features

- **Design-First Approach**: Generates pseudocode and flowcharts before any code implementation
- **User Approval Workflow**: Requires explicit user approval before proceeding with implementation
- **Specialized Agents**: Expert agents for callbacks, memory sessions, best practices, and evaluation
- **Comprehensive Code Generation**: Produces production-ready agent code with proper structure
- **Built-in Review**: Automatic code review for ADK best practices and security
- **Evaluation Support**: Generates test cases and evaluation criteria for quality assurance

## Architecture

The ADK Agent Builder uses a multi-agent architecture with the following specialized agents:

```
Orchestrator Agent (root)
├── Design Agent
│   └── Generates pseudocode and flowcharts
├── Specialist Agents
│   ├── Callbacks Agent (before/after agent, model, tool callbacks)
│   └── Memory Sessions Agent (session state, long-term memory)
├── Review Agents
│   ├── Best Practices Agent (code quality, patterns)
│   └── Evaluation Agent (test cases, metrics)
└── Code Generator Agent
    └── Produces final implementation
```

## Workflow

```mermaid
flowchart TD
    A[User Request] --> B[Orchestrator Agent]
    B --> C[Design Agent]
    C --> D{Pseudocode & Flowchart}
    D --> E[User Approval?]
    E -->|No| C
    E -->|Yes| F[Specialist Agents]
    F --> G[Callbacks Agent]
    F --> H[Memory Sessions Agent]
    G --> I[Review Agents]
    H --> I
    I --> J[Best Practices Agent]
    I --> K[Evaluation Agent]
    J --> L[Code Generator Agent]
    K --> L
    L --> M[Final Implementation]
    M --> N[User Delivery]
```

## Installation

```bash
# Clone the repository
git clone https://github.com/RawleySM/big-3-super-agent.git
cd big-3-super-agent/adk_agent_builder

# Install dependencies
pip install -r requirements.txt

# Or install as a package
pip install -e .
```

## Quick Start

```python
from adk_agent_builder import root_agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService

# Create a runner with session support
session_service = InMemorySessionService()
runner = Runner(
    agent=root_agent,
    app_name="adk_builder",
    session_service=session_service,
)

# Run the agent builder
async def build_agent():
    response = await runner.run_async(
        user_id="developer_1",
        session_id="build_session_1",
        new_message=types.Content(
            parts=[types.Part(text="""
                Build me an agent that:
                - Helps users manage their tasks
                - Has callbacks for logging
                - Remembers user preferences across sessions
                - Can add, complete, and list tasks
            """)],
            role="user"
        )
    )
    return response

# The agent will:
# 1. Analyze your requirements
# 2. Generate pseudocode and flowcharts
# 3. Wait for your approval
# 4. Generate the complete implementation
```

## Specialized Agents

### Design Agent

Generates design artifacts before implementation:
- **Pseudocode**: High-level algorithmic representation
- **Flowcharts**: Mermaid diagrams showing workflow
- **Component Diagrams**: Architecture visualization

### Callbacks Agent

Expert in ADK callback implementation:
- `before_agent_callback` / `after_agent_callback`
- `before_model_callback` / `after_model_callback`
- `before_tool_callback` / `after_tool_callback`

### Memory Sessions Agent

Handles session and memory management:
- `SessionService` configuration (InMemory, Database, VertexAI)
- Session state management
- Long-term `MemoryService` integration
- Artifact storage

### Best Practices Agent

Reviews code for ADK best practices:
- Agent definition patterns
- Callback implementation standards
- Tool documentation requirements
- Security considerations

### Evaluation Agent

Generates evaluation artifacts:
- Test cases (`.test.json`)
- Evaluation sets (`.evalset.json`)
- Custom metrics
- Trajectory tests for multi-turn conversations

## Project Structure

```
adk_agent_builder/
├── __init__.py                 # Package initialization
├── agent.py                    # Main orchestrator agent
├── agents/
│   ├── __init__.py
│   ├── design_agent.py         # Pseudocode/flowchart generation
│   ├── callbacks_agent.py      # Callback specialist
│   ├── memory_agent.py         # Memory/sessions specialist
│   ├── best_practices_agent.py # Code review
│   ├── evaluation_agent.py     # Test generation
│   └── code_generator_agent.py # Code generation
├── tools/
│   ├── __init__.py
│   └── orchestrator_tools.py   # Workflow management tools
├── templates/                  # Code templates
├── prompts/                    # Agent prompts
├── tests/
│   ├── __init__.py
│   ├── test_orchestrator.py
│   └── evaluation.test.json
├── README.md
├── requirements.txt
└── pyproject.toml
```

## Configuration

### Environment Variables

```bash
# Required: Google API key for Gemini models
export GOOGLE_API_KEY="your-api-key"

# Optional: Vertex AI configuration
export GOOGLE_CLOUD_PROJECT="your-project-id"
export GOOGLE_CLOUD_LOCATION="us-central1"
```

### Model Configuration

The default model is `gemini-2.0-flash`. You can customize this in the agent definitions:

```python
from google.adk.agents import LlmAgent

agent = LlmAgent(
    model="gemini-2.0-flash",  # or "gemini-1.5-pro", etc.
    name="my_agent",
    # ...
)
```

## Testing

Run the test suite:

```bash
# Run unit tests
pytest tests/

# Run evaluation tests
adk eval tests/evaluation.test.json
```

## Examples

### Building a Simple Agent

```python
# Request to the ADK Agent Builder
"""
Build an agent that can:
- Search the web for information
- Summarize search results
- Remember previous searches in the session
"""
```

The builder will generate:
1. Pseudocode showing the search → summarize → store flow
2. A flowchart visualizing the workflow
3. After approval: Complete implementation with tools, callbacks, and tests

### Building an Agent with Callbacks

```python
# Request with callback requirements
"""
Build a customer support agent with:
- Logging callbacks for all interactions
- Input validation before processing
- Response sanitization after model calls
- Tool execution monitoring
"""
```

## Contributing

Contributions are welcome! Please read our contributing guidelines and submit pull requests.

## License

Apache License 2.0 - see [LICENSE](LICENSE) for details.

## Acknowledgments

Built with [Google Agent Development Kit (ADK)](https://google.github.io/adk-docs/)
