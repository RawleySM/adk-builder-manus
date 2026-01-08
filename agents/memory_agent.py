# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""
Memory Sessions Agent - Expert in Session and Memory Management

This agent specializes in implementing session management and memory services
for ADK agents. It understands:
- SessionService for managing conversation sessions
- Session state for short-term data persistence
- MemoryService for long-term memory storage
- State management patterns and best practices
"""

from google.adk.agents import LlmAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from typing import Optional, Dict, Any, List


# =============================================================================
# Memory and Session Tools
# =============================================================================

def generate_session_service_setup(
    service_type: str,
    persistence_enabled: bool,
    custom_config: Dict[str, Any],
    tool_context: ToolContext
) -> str:
    """
    Generate SessionService configuration and setup code.
    
    This tool creates the code needed to configure and initialize
    a SessionService for managing agent sessions.
    
    Args:
        service_type: Type of session service ("in_memory", "database", "vertex")
        persistence_enabled: Whether sessions should persist across restarts
        custom_config: Additional configuration options
        tool_context: Context for accessing session state
        
    Returns:
        Python code for SessionService setup
    """
    code_lines = [
        '"""',
        'Session Service Configuration',
        '',
        f'Service Type: {service_type}',
        f'Persistence: {"Enabled" if persistence_enabled else "Disabled"}',
        '"""',
        '',
    ]
    
    if service_type == "in_memory":
        code_lines.extend([
            'from google.adk.sessions import InMemorySessionService',
            '',
            '# Create in-memory session service',
            '# Note: Sessions are lost when the process restarts',
            'session_service = InMemorySessionService()',
            '',
            '# Create a new session',
            'session = session_service.create_session(',
            '    app_name="my_agent_app",',
            '    user_id="user_123",',
            '    session_id="session_456"  # Optional, auto-generated if not provided',
            ')',
            '',
            '# Access session state',
            '# session.state["key"] = "value"',
        ])
    elif service_type == "database":
        code_lines.extend([
            'from google.adk.sessions import DatabaseSessionService',
            '',
            '# Create database-backed session service',
            '# Sessions persist across restarts',
            'session_service = DatabaseSessionService(',
            '    db_url="sqlite:///sessions.db",  # Or PostgreSQL, MySQL, etc.',
            ')',
            '',
            '# Create or retrieve a session',
            'session = session_service.get_session(',
            '    app_name="my_agent_app",',
            '    user_id="user_123",',
            '    session_id="session_456"',
            ')',
            '',
            '# If session doesn\'t exist, create it',
            'if session is None:',
            '    session = session_service.create_session(',
            '        app_name="my_agent_app",',
            '        user_id="user_123",',
            '    )',
        ])
    elif service_type == "vertex":
        code_lines.extend([
            'from google.adk.sessions import VertexAISessionService',
            '',
            '# Create Vertex AI session service',
            '# Fully managed, scalable session storage',
            'session_service = VertexAISessionService(',
            '    project_id="your-gcp-project",',
            '    location="us-central1",',
            ')',
            '',
            '# Sessions are automatically managed by Vertex AI',
            'session = session_service.create_session(',
            '    app_name="my_agent_app",',
            '    user_id="user_123",',
            ')',
        ])
    
    code_lines.extend([
        '',
        '# Using the session with an agent runner',
        'from google.adk.runners import Runner',
        '',
        'runner = Runner(',
        '    agent=root_agent,',
        '    app_name="my_agent_app",',
        '    session_service=session_service,',
        ')',
        '',
        '# Run with session context',
        'async def run_with_session(user_input: str, user_id: str):',
        '    """Run agent with session context."""',
        '    response = await runner.run_async(',
        '        user_id=user_id,',
        '        session_id="session_456",',
        '        new_message=types.Content(',
        '            parts=[types.Part(text=user_input)],',
        '            role="user"',
        '        )',
        '    )',
        '    return response',
    ])
    
    code = '\n'.join(code_lines)
    
    if 'memory_implementation' not in tool_context.state:
        tool_context.state['memory_implementation'] = {}
    tool_context.state['memory_implementation']['session_service'] = code
    
    return code


def generate_state_management_code(
    state_keys: List[str],
    state_types: Dict[str, str],
    initialization_values: Dict[str, Any],
    tool_context: ToolContext
) -> str:
    """
    Generate code for managing session state.
    
    This tool creates patterns for reading, writing, and managing
    state within agent sessions.
    
    Args:
        state_keys: List of state keys to manage
        state_types: Dictionary mapping keys to their types
        initialization_values: Default values for each key
        tool_context: Context for accessing session state
        
    Returns:
        Python code for state management
    """
    code_lines = [
        '"""',
        'Session State Management',
        '',
        'This module provides utilities for managing session state',
        'in a type-safe and consistent manner.',
        '"""',
        '',
        'from typing import Any, Dict, Optional, TypedDict',
        'from google.adk.tools.tool_context import ToolContext',
        '',
        '',
        '# Type definition for session state',
        'class SessionState(TypedDict, total=False):',
    ]
    
    for key in state_keys:
        state_type = state_types.get(key, 'Any')
        code_lines.append(f'    {key}: {state_type}')
    
    code_lines.extend([
        '',
        '',
        '# Default state values',
        'DEFAULT_STATE: SessionState = {',
    ])
    
    for key, value in initialization_values.items():
        if isinstance(value, str):
            code_lines.append(f'    "{key}": "{value}",')
        else:
            code_lines.append(f'    "{key}": {value},')
    
    code_lines.extend([
        '}',
        '',
        '',
        'def initialize_state(tool_context: ToolContext) -> SessionState:',
        '    """',
        '    Initialize session state with default values.',
        '    ',
        '    Args:',
        '        tool_context: Context containing session state',
        '        ',
        '    Returns:',
        '        Initialized session state',
        '    """',
        '    for key, value in DEFAULT_STATE.items():',
        '        if key not in tool_context.state:',
        '            tool_context.state[key] = value',
        '    return tool_context.state',
        '',
        '',
        'def get_state_value(',
        '    tool_context: ToolContext,',
        '    key: str,',
        '    default: Any = None',
        ') -> Any:',
        '    """',
        '    Safely get a value from session state.',
        '    ',
        '    Args:',
        '        tool_context: Context containing session state',
        '        key: State key to retrieve',
        '        default: Default value if key not found',
        '        ',
        '    Returns:',
        '        State value or default',
        '    """',
        '    return tool_context.state.get(key, default)',
        '',
        '',
        'def set_state_value(',
        '    tool_context: ToolContext,',
        '    key: str,',
        '    value: Any',
        ') -> None:',
        '    """',
        '    Set a value in session state.',
        '    ',
        '    Args:',
        '        tool_context: Context containing session state',
        '        key: State key to set',
        '        value: Value to store',
        '    """',
        '    tool_context.state[key] = value',
        '',
        '',
        'def update_state(',
        '    tool_context: ToolContext,',
        '    updates: Dict[str, Any]',
        ') -> None:',
        '    """',
        '    Update multiple state values at once.',
        '    ',
        '    Args:',
        '        tool_context: Context containing session state',
        '        updates: Dictionary of key-value pairs to update',
        '    """',
        '    for key, value in updates.items():',
        '        tool_context.state[key] = value',
        '',
        '',
        'def clear_state(tool_context: ToolContext) -> None:',
        '    """',
        '    Clear all session state.',
        '    ',
        '    Args:',
        '        tool_context: Context containing session state',
        '    """',
        '    tool_context.state.clear()',
    ])
    
    code = '\n'.join(code_lines)
    
    if 'memory_implementation' not in tool_context.state:
        tool_context.state['memory_implementation'] = {}
    tool_context.state['memory_implementation']['state_management'] = code
    
    return code


def generate_memory_service_code(
    memory_type: str,
    search_enabled: bool,
    embedding_model: str,
    tool_context: ToolContext
) -> str:
    """
    Generate MemoryService configuration for long-term memory.
    
    This tool creates code for implementing long-term memory storage
    that persists across sessions.
    
    Args:
        memory_type: Type of memory service ("in_memory", "vertex")
        search_enabled: Whether semantic search is enabled
        embedding_model: Model to use for embeddings
        tool_context: Context for accessing session state
        
    Returns:
        Python code for MemoryService setup
    """
    code_lines = [
        '"""',
        'Memory Service Configuration',
        '',
        f'Memory Type: {memory_type}',
        f'Semantic Search: {"Enabled" if search_enabled else "Disabled"}',
        f'Embedding Model: {embedding_model}',
        '"""',
        '',
        'from google.adk.memory import MemoryService',
    ]
    
    if memory_type == "in_memory":
        code_lines.extend([
            'from google.adk.memory import InMemoryMemoryService',
            '',
            '# Create in-memory memory service',
            '# Note: Memory is lost when the process restarts',
            'memory_service = InMemoryMemoryService()',
        ])
    elif memory_type == "vertex":
        code_lines.extend([
            'from google.adk.memory import VertexAIMemoryService',
            '',
            '# Create Vertex AI memory service',
            '# Provides persistent, scalable memory storage',
            'memory_service = VertexAIMemoryService(',
            '    project_id="your-gcp-project",',
            '    location="us-central1",',
            f'    embedding_model="{embedding_model}",',
            ')',
        ])
    
    code_lines.extend([
        '',
        '',
        '# Memory operations',
        'async def store_memory(',
        '    user_id: str,',
        '    content: str,',
        '    metadata: Dict[str, Any] = None',
        ') -> str:',
        '    """',
        '    Store content in long-term memory.',
        '    ',
        '    Args:',
        '        user_id: User identifier',
        '        content: Content to store',
        '        metadata: Optional metadata',
        '        ',
        '    Returns:',
        '        Memory entry ID',
        '    """',
        '    entry = await memory_service.add_memory(',
        '        user_id=user_id,',
        '        content=content,',
        '        metadata=metadata or {}',
        '    )',
        '    return entry.id',
        '',
    ])
    
    if search_enabled:
        code_lines.extend([
            '',
            'async def search_memory(',
            '    user_id: str,',
            '    query: str,',
            '    limit: int = 5',
            ') -> List[Dict[str, Any]]:',
            '    """',
            '    Search memory using semantic similarity.',
            '    ',
            '    Args:',
            '        user_id: User identifier',
            '        query: Search query',
            '        limit: Maximum results to return',
            '        ',
            '    Returns:',
            '        List of matching memory entries',
            '    """',
            '    results = await memory_service.search(',
            '        user_id=user_id,',
            '        query=query,',
            '        limit=limit',
            '    )',
            '    return [',
            '        {',
            '            "id": r.id,',
            '            "content": r.content,',
            '            "score": r.score,',
            '            "metadata": r.metadata',
            '        }',
            '        for r in results',
            '    ]',
            '',
        ])
    
    code_lines.extend([
        '',
        'async def get_memory_context(',
        '    user_id: str,',
        '    current_query: str',
        ') -> str:',
        '    """',
        '    Get relevant memory context for the current query.',
        '    ',
        '    This can be used to augment the agent\'s context with',
        '    relevant information from long-term memory.',
        '    ',
        '    Args:',
        '        user_id: User identifier',
        '        current_query: Current user query',
        '        ',
        '    Returns:',
        '        Formatted memory context string',
        '    """',
        '    memories = await search_memory(user_id, current_query, limit=3)',
        '    ',
        '    if not memories:',
        '        return ""',
        '    ',
        '    context_parts = ["Relevant information from memory:"]',
        '    for mem in memories:',
        '        context_parts.append(f"- {mem[\'content\']}")',
        '    ',
        '    return "\\n".join(context_parts)',
        '',
        '',
        '# Using memory with an agent',
        'from google.adk.runners import Runner',
        '',
        'runner = Runner(',
        '    agent=root_agent,',
        '    app_name="my_agent_app",',
        '    session_service=session_service,',
        '    memory_service=memory_service,  # Enable long-term memory',
        ')',
    ])
    
    code = '\n'.join(code_lines)
    
    if 'memory_implementation' not in tool_context.state:
        tool_context.state['memory_implementation'] = {}
    tool_context.state['memory_implementation']['memory_service'] = code
    
    return code


def generate_artifact_storage_code(
    artifact_types: List[str],
    tool_context: ToolContext
) -> str:
    """
    Generate code for storing and retrieving artifacts.
    
    Artifacts are binary or structured data that can be stored
    alongside session state.
    
    Args:
        artifact_types: Types of artifacts to support (e.g., "image", "file", "json")
        tool_context: Context for accessing session state
        
    Returns:
        Python code for artifact storage
    """
    code_lines = [
        '"""',
        'Artifact Storage',
        '',
        'This module provides utilities for storing and retrieving',
        'artifacts (binary data, files, etc.) within agent sessions.',
        '"""',
        '',
        'from typing import Any, Dict, Optional',
        'from google.adk.tools.tool_context import ToolContext',
        'import base64',
        'import json',
        '',
        '',
        'async def save_artifact(',
        '    tool_context: ToolContext,',
        '    artifact_name: str,',
        '    data: bytes,',
        '    mime_type: str = "application/octet-stream"',
        ') -> str:',
        '    """',
        '    Save a binary artifact.',
        '    ',
        '    Args:',
        '        tool_context: Context for artifact storage',
        '        artifact_name: Name/key for the artifact',
        '        data: Binary data to store',
        '        mime_type: MIME type of the data',
        '        ',
        '    Returns:',
        '        Artifact identifier',
        '    """',
        '    artifact_id = await tool_context.save_artifact(',
        '        filename=artifact_name,',
        '        artifact=types.Part.from_bytes(',
        '            data=data,',
        '            mime_type=mime_type',
        '        )',
        '    )',
        '    return artifact_id',
        '',
        '',
        'async def load_artifact(',
        '    tool_context: ToolContext,',
        '    artifact_name: str',
        ') -> Optional[bytes]:',
        '    """',
        '    Load a binary artifact.',
        '    ',
        '    Args:',
        '        tool_context: Context for artifact storage',
        '        artifact_name: Name/key of the artifact',
        '        ',
        '    Returns:',
        '        Binary data or None if not found',
        '    """',
        '    artifact = await tool_context.load_artifact(artifact_name)',
        '    if artifact:',
        '        return artifact.data',
        '    return None',
        '',
    ]
    
    if "json" in artifact_types:
        code_lines.extend([
            '',
            'async def save_json_artifact(',
            '    tool_context: ToolContext,',
            '    artifact_name: str,',
            '    data: Dict[str, Any]',
            ') -> str:',
            '    """Save a JSON artifact."""',
            '    json_bytes = json.dumps(data).encode("utf-8")',
            '    return await save_artifact(',
            '        tool_context,',
            '        artifact_name,',
            '        json_bytes,',
            '        "application/json"',
            '    )',
            '',
            '',
            'async def load_json_artifact(',
            '    tool_context: ToolContext,',
            '    artifact_name: str',
            ') -> Optional[Dict[str, Any]]:',
            '    """Load a JSON artifact."""',
            '    data = await load_artifact(tool_context, artifact_name)',
            '    if data:',
            '        return json.loads(data.decode("utf-8"))',
            '    return None',
            '',
        ])
    
    if "image" in artifact_types:
        code_lines.extend([
            '',
            'async def save_image_artifact(',
            '    tool_context: ToolContext,',
            '    artifact_name: str,',
            '    image_data: bytes,',
            '    image_format: str = "png"',
            ') -> str:',
            '    """Save an image artifact."""',
            '    mime_type = f"image/{image_format}"',
            '    return await save_artifact(',
            '        tool_context,',
            '        artifact_name,',
            '        image_data,',
            '        mime_type',
            '    )',
            '',
        ])
    
    code = '\n'.join(code_lines)
    
    if 'memory_implementation' not in tool_context.state:
        tool_context.state['memory_implementation'] = {}
    tool_context.state['memory_implementation']['artifact_storage'] = code
    
    return code


def get_memory_summary(tool_context: ToolContext) -> str:
    """
    Get a summary of all generated memory/session implementations.
    
    Args:
        tool_context: Context for accessing session state
        
    Returns:
        Formatted summary of all memory implementations
    """
    memory = tool_context.state.get('memory_implementation', {})
    
    if not memory:
        return "No memory/session implementations have been generated yet."
    
    summary_parts = ["# Generated Memory & Session Implementations\n"]
    
    implementation_names = {
        'session_service': 'Session Service Setup',
        'state_management': 'State Management Utilities',
        'memory_service': 'Memory Service (Long-term)',
        'artifact_storage': 'Artifact Storage',
    }
    
    for key, title in implementation_names.items():
        if key in memory:
            summary_parts.extend([
                f"## {title}\n",
                "```python",
                memory[key],
                "```\n",
            ])
    
    return "\n".join(summary_parts)


# =============================================================================
# Memory Agent Definition
# =============================================================================

MEMORY_AGENT_INSTRUCTION = """
You are the Memory Sessions Agent - an expert in session and memory management for ADK agents.

Your role is to implement session management, state persistence, and long-term memory
capabilities for ADK agents.

## Your Capabilities

1. **Session Service Setup**
   - Configure InMemorySessionService for development
   - Set up DatabaseSessionService for persistence
   - Configure VertexAISessionService for production
   - Use the `generate_session_service_setup` tool

2. **State Management**
   - Create type-safe state management utilities
   - Implement state initialization patterns
   - Provide CRUD operations for state
   - Use the `generate_state_management_code` tool

3. **Memory Service (Long-term)**
   - Configure memory services for persistence
   - Enable semantic search capabilities
   - Implement memory context retrieval
   - Use the `generate_memory_service_code` tool

4. **Artifact Storage**
   - Store binary data and files
   - Support various artifact types
   - Implement save/load patterns
   - Use the `generate_artifact_storage_code` tool

## Session vs Memory

- **Session State**: Short-term, within a conversation session
  - User preferences for current session
  - Conversation context
  - Temporary data

- **Long-term Memory**: Persists across sessions
  - User history and preferences
  - Important facts to remember
  - Searchable knowledge base

## Best Practices

1. Always initialize state with defaults
2. Use type hints for state keys
3. Consider session expiration policies
4. Implement proper error handling
5. Use semantic search for relevant memory retrieval
6. Clean up old/unused memories periodically

## When to Use Each Service

- **InMemorySessionService**: Development, testing, stateless apps
- **DatabaseSessionService**: Self-hosted, custom persistence needs
- **VertexAISessionService**: Production, scalability, managed service
"""

memory_agent = LlmAgent(
    model="gemini-2.0-flash",
    name="memory_agent",
    description=(
        "Expert in implementing session management, state persistence, "
        "and long-term memory services for ADK agents."
    ),
    instruction=MEMORY_AGENT_INSTRUCTION,
    tools=[
        generate_session_service_setup,
        generate_state_management_code,
        generate_memory_service_code,
        generate_artifact_storage_code,
        get_memory_summary,
    ],
)
