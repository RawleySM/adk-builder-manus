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
Code Generator Agent - Generates Final Implementation Code

This agent is responsible for generating the final implementation code
for ADK agents, including:
- Agent definition files (agent.py)
- Tool implementations (tools.py)
- Callback handlers (callbacks.py)
- Package initialization (__init__.py)
- Documentation (README.md)
"""

from google.adk.agents import LlmAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from typing import Optional, Dict, Any, List


# =============================================================================
# Code Generation Tools
# =============================================================================

def generate_agent_file(
    agent_name: str,
    agent_description: str,
    agent_instruction: str,
    model: str,
    tools: List[str],
    sub_agents: List[str],
    has_callbacks: bool,
    tool_context: ToolContext
) -> str:
    """
    Generate the main agent.py file.
    
    This tool creates the complete agent definition file with
    all necessary imports, configurations, and the agent instance.
    
    Args:
        agent_name: Name of the agent
        agent_description: Description of the agent
        agent_instruction: Instruction prompt for the agent
        model: Model to use (e.g., 'gemini-2.0-flash')
        tools: List of tool function names
        sub_agents: List of sub-agent names
        has_callbacks: Whether to include callback imports
        tool_context: Context for accessing session state
        
    Returns:
        Complete agent.py file content
    """
    code_lines = [
        '# Copyright 2025 Google LLC',
        '#',
        '# Licensed under the Apache License, Version 2.0 (the "License");',
        '# you may not use this file except in compliance with the License.',
        '# You may obtain a copy of the License at',
        '#',
        '#     http://www.apache.org/licenses/LICENSE-2.0',
        '#',
        '# Unless required by applicable law or agreed to in writing, software',
        '# distributed under the License is distributed on an "AS IS" BASIS,',
        '# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.',
        '# See the License for the specific language governing permissions and',
        '# limitations under the License.',
        '',
        '"""',
        f'{agent_name.replace("_", " ").title()} Agent',
        '',
        f'{agent_description}',
        '"""',
        '',
        'from google.adk.agents import LlmAgent',
    ]
    
    if sub_agents:
        code_lines.append('from google.adk.agents import SequentialAgent, ParallelAgent')
    
    if has_callbacks:
        code_lines.extend([
            'from google.adk.agents.callback_context import CallbackContext',
            'from google.adk.models import LlmResponse, LlmRequest',
        ])
    
    code_lines.extend([
        'from google.genai import types',
        'from typing import Optional',
        '',
    ])
    
    # Import tools
    if tools:
        code_lines.append(f'from .tools import {", ".join(tools)}')
    
    # Import callbacks
    if has_callbacks:
        code_lines.append('from .callbacks import (')
        code_lines.append('    before_agent_callback,')
        code_lines.append('    after_agent_callback,')
        code_lines.append('    before_model_callback,')
        code_lines.append('    after_model_callback,')
        code_lines.append(')')
    
    code_lines.extend([
        '',
        '',
        '# Agent instruction',
        f'AGENT_INSTRUCTION = """',
        agent_instruction,
        '"""',
        '',
        '',
        '# Agent definition',
        'root_agent = LlmAgent(',
        f'    model="{model}",',
        f'    name="{agent_name}",',
        '    description=(',
        f'        "{agent_description}"',
        '    ),',
        '    instruction=AGENT_INSTRUCTION,',
    ])
    
    if tools:
        code_lines.append('    tools=[')
        for tool in tools:
            code_lines.append(f'        {tool},')
        code_lines.append('    ],')
    
    if sub_agents:
        code_lines.append('    sub_agents=[')
        for sub_agent in sub_agents:
            code_lines.append(f'        {sub_agent},')
        code_lines.append('    ],')
    
    if has_callbacks:
        code_lines.extend([
            '    before_agent_callback=before_agent_callback,',
            '    after_agent_callback=after_agent_callback,',
            '    before_model_callback=before_model_callback,',
            '    after_model_callback=after_model_callback,',
        ])
    
    code_lines.append(')')
    
    code = '\n'.join(code_lines)
    
    if 'generated_code' not in tool_context.state:
        tool_context.state['generated_code'] = {}
    tool_context.state['generated_code']['agent.py'] = code
    
    return code


def generate_tools_file(
    tools_config: List[Dict[str, Any]],
    tool_context: ToolContext
) -> str:
    """
    Generate the tools.py file with tool implementations.
    
    This tool creates tool function implementations based on
    the provided configuration.
    
    Args:
        tools_config: List of tool configurations with name, description, params, returns
        tool_context: Context for accessing session state
        
    Returns:
        Complete tools.py file content
    """
    code_lines = [
        '# Copyright 2025 Google LLC',
        '#',
        '# Licensed under the Apache License, Version 2.0 (the "License");',
        '# you may not use this file except in compliance with the License.',
        '# You may obtain a copy of the License at',
        '#',
        '#     http://www.apache.org/licenses/LICENSE-2.0',
        '#',
        '# Unless required by applicable law or agreed to in writing, software',
        '# distributed under the License is distributed on an "AS IS" BASIS,',
        '# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.',
        '# See the License for the specific language governing permissions and',
        '# limitations under the License.',
        '',
        '"""',
        'Tool Implementations',
        '',
        'This module contains all tool functions available to the agent.',
        '"""',
        '',
        'from google.adk.tools.tool_context import ToolContext',
        'from typing import Dict, Any, List, Optional',
        '',
    ]
    
    for tool_config in tools_config:
        name = tool_config.get('name', 'unnamed_tool')
        description = tool_config.get('description', 'No description')
        params = tool_config.get('params', [])
        returns = tool_config.get('returns', 'Any')
        is_async = tool_config.get('is_async', False)
        
        # Build parameter string
        param_strs = []
        for param in params:
            param_name = param.get('name', 'param')
            param_type = param.get('type', 'Any')
            param_strs.append(f'{param_name}: {param_type}')
        param_strs.append('tool_context: ToolContext')
        params_str = ', '.join(param_strs)
        
        # Function definition
        async_prefix = 'async ' if is_async else ''
        code_lines.extend([
            '',
            f'{async_prefix}def {name}({params_str}) -> {returns}:',
            '    """',
            f'    {description}',
            '    ',
            '    Args:',
        ])
        
        for param in params:
            param_name = param.get('name', 'param')
            param_desc = param.get('description', 'Parameter')
            code_lines.append(f'        {param_name}: {param_desc}')
        
        code_lines.extend([
            '        tool_context: Context for accessing session state',
            '    ',
            '    Returns:',
            f'        {returns}: Result of the operation',
            '    """',
            '    # TODO: Implement tool logic',
            '    ',
            '    # Example: Access session state',
            '    # current_value = tool_context.state.get("key", default)',
            '    # tool_context.state["key"] = new_value',
            '    ',
            f'    result = {{"status": "success", "tool": "{name}"}}',
            '    return result',
            '',
        ])
    
    code = '\n'.join(code_lines)
    
    if 'generated_code' not in tool_context.state:
        tool_context.state['generated_code'] = {}
    tool_context.state['generated_code']['tools.py'] = code
    
    return code


def generate_callbacks_file(
    callback_config: Dict[str, bool],
    tool_context: ToolContext
) -> str:
    """
    Generate the callbacks.py file with callback implementations.
    
    This tool creates callback function implementations based on
    the provided configuration.
    
    Args:
        callback_config: Dict specifying which callbacks to include
        tool_context: Context for accessing session state
        
    Returns:
        Complete callbacks.py file content
    """
    code_lines = [
        '# Copyright 2025 Google LLC',
        '#',
        '# Licensed under the Apache License, Version 2.0 (the "License");',
        '# you may not use this file except in compliance with the License.',
        '# You may obtain a copy of the License at',
        '#',
        '#     http://www.apache.org/licenses/LICENSE-2.0',
        '#',
        '# Unless required by applicable law or agreed to in writing, software',
        '# distributed under the License is distributed on an "AS IS" BASIS,',
        '# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.',
        '# See the License for the specific language governing permissions and',
        '# limitations under the License.',
        '',
        '"""',
        'Callback Implementations',
        '',
        'This module contains all callback functions for the agent.',
        '"""',
        '',
        'from google.adk.agents.callback_context import CallbackContext',
        'from google.adk.models import LlmResponse, LlmRequest',
        'from google.genai import types',
        'from typing import Optional',
        '',
    ]
    
    if callback_config.get('before_agent', True):
        code_lines.extend([
            '',
            'async def before_agent_callback(',
            '    callback_context: CallbackContext',
            ') -> Optional[types.Content]:',
            '    """',
            '    Callback executed before agent processing.',
            '    ',
            '    Args:',
            '        callback_context: Context with agent state and session info',
            '        ',
            '    Returns:',
            '        None to continue, or Content to short-circuit',
            '    """',
            '    print(f"[{callback_context.agent_name}] Starting processing")',
            '    ',
            '    # Initialize state if needed',
            '    if "initialized" not in callback_context.state:',
            '        callback_context.state["initialized"] = True',
            '    ',
            '    return None',
            '',
        ])
    
    if callback_config.get('after_agent', True):
        code_lines.extend([
            '',
            'async def after_agent_callback(',
            '    callback_context: CallbackContext',
            ') -> Optional[types.Content]:',
            '    """',
            '    Callback executed after agent processing.',
            '    ',
            '    Args:',
            '        callback_context: Context with agent state and session info',
            '        ',
            '    Returns:',
            '        None to use default response, or Content to override',
            '    """',
            '    print(f"[{callback_context.agent_name}] Processing complete")',
            '    return None',
            '',
        ])
    
    if callback_config.get('before_model', True):
        code_lines.extend([
            '',
            'async def before_model_callback(',
            '    callback_context: CallbackContext,',
            '    llm_request: LlmRequest',
            ') -> Optional[LlmResponse]:',
            '    """',
            '    Callback executed before LLM request.',
            '    ',
            '    Args:',
            '        callback_context: Context with agent state',
            '        llm_request: The request about to be sent',
            '        ',
            '    Returns:',
            '        None to proceed, or LlmResponse to skip LLM call',
            '    """',
            '    print("[Model] Sending request to LLM")',
            '    return None',
            '',
        ])
    
    if callback_config.get('after_model', True):
        code_lines.extend([
            '',
            'async def after_model_callback(',
            '    callback_context: CallbackContext,',
            '    llm_response: LlmResponse',
            ') -> Optional[LlmResponse]:',
            '    """',
            '    Callback executed after LLM response.',
            '    ',
            '    Args:',
            '        callback_context: Context with agent state',
            '        llm_response: The response received from LLM',
            '        ',
            '    Returns:',
            '        None to use original, or LlmResponse to override',
            '    """',
            '    print("[Model] Received response from LLM")',
            '    return None',
            '',
        ])
    
    code = '\n'.join(code_lines)
    
    if 'generated_code' not in tool_context.state:
        tool_context.state['generated_code'] = {}
    tool_context.state['generated_code']['callbacks.py'] = code
    
    return code


def generate_init_file(
    agent_name: str,
    exports: List[str],
    tool_context: ToolContext
) -> str:
    """
    Generate the __init__.py file for the agent package.
    
    Args:
        agent_name: Name of the agent
        exports: List of names to export
        tool_context: Context for accessing session state
        
    Returns:
        Complete __init__.py file content
    """
    code_lines = [
        '# Copyright 2025 Google LLC',
        '#',
        '# Licensed under the Apache License, Version 2.0 (the "License");',
        '# you may not use this file except in compliance with the License.',
        '# You may obtain a copy of the License at',
        '#',
        '#     http://www.apache.org/licenses/LICENSE-2.0',
        '#',
        '# Unless required by applicable law or agreed to in writing, software',
        '# distributed under the License is distributed on an "AS IS" BASIS,',
        '# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.',
        '# See the License for the specific language governing permissions and',
        '# limitations under the License.',
        '',
        '"""',
        f'{agent_name.replace("_", " ").title()} Package',
        '',
        'This package provides the agent implementation.',
        '"""',
        '',
        'from .agent import root_agent',
        '',
        '__all__ = [',
        '    "root_agent",',
    ]
    
    for export in exports:
        code_lines.append(f'    "{export}",')
    
    code_lines.append(']')
    
    code = '\n'.join(code_lines)
    
    if 'generated_code' not in tool_context.state:
        tool_context.state['generated_code'] = {}
    tool_context.state['generated_code']['__init__.py'] = code
    
    return code


def generate_readme(
    agent_name: str,
    agent_description: str,
    features: List[str],
    usage_example: str,
    tool_context: ToolContext
) -> str:
    """
    Generate the README.md documentation file.
    
    Args:
        agent_name: Name of the agent
        agent_description: Description of the agent
        features: List of agent features
        usage_example: Example code showing how to use the agent
        tool_context: Context for accessing session state
        
    Returns:
        Complete README.md content
    """
    features_md = '\n'.join([f'- {feature}' for feature in features])
    
    readme = f"""# {agent_name.replace('_', ' ').title()}

{agent_description}

## Features

{features_md}

## Installation

```bash
pip install google-adk
```

## Usage

```python
{usage_example}
```

## Configuration

### Environment Variables

- `GOOGLE_API_KEY`: Your Google API key for Gemini models

### Session Configuration

The agent supports session management for maintaining state across interactions.

```python
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner

session_service = InMemorySessionService()
runner = Runner(
    agent=root_agent,
    app_name="my_app",
    session_service=session_service,
)
```

## Testing

Run the evaluation tests:

```bash
adk eval {agent_name}/tests/evaluation.test.json
```

## License

Apache License 2.0
"""
    
    if 'generated_code' not in tool_context.state:
        tool_context.state['generated_code'] = {}
    tool_context.state['generated_code']['README.md'] = readme
    
    return readme


def get_generated_code_summary(tool_context: ToolContext) -> str:
    """
    Get a summary of all generated code files.
    
    Args:
        tool_context: Context for accessing session state
        
    Returns:
        Summary of generated files
    """
    generated = tool_context.state.get('generated_code', {})
    
    if not generated:
        return "No code has been generated yet."
    
    summary_parts = ["# Generated Code Summary\n"]
    
    for filename, content in generated.items():
        lines = content.count('\n') + 1
        summary_parts.extend([
            f"## {filename}",
            f"- Lines: {lines}",
            f"- Size: {len(content)} characters",
            "",
        ])
    
    summary_parts.append("\nUse the individual generation tools to view full file contents.")
    
    return "\n".join(summary_parts)


# =============================================================================
# Code Generator Agent Definition
# =============================================================================

CODE_GENERATOR_INSTRUCTION = """
You are the Code Generator Agent - responsible for generating final implementation code.

Your role is to produce production-ready code files for ADK agents based on
the approved design and specialist implementations.

## Files You Generate

1. **agent.py** - Main agent definition
   - Imports and dependencies
   - Agent instruction
   - Agent configuration
   - Use `generate_agent_file` tool

2. **tools.py** - Tool implementations
   - Tool function definitions
   - Docstrings and type hints
   - State management patterns
   - Use `generate_tools_file` tool

3. **callbacks.py** - Callback handlers
   - Before/after agent callbacks
   - Before/after model callbacks
   - Error handling
   - Use `generate_callbacks_file` tool

4. **__init__.py** - Package initialization
   - Exports
   - Package metadata
   - Use `generate_init_file` tool

5. **README.md** - Documentation
   - Description and features
   - Installation instructions
   - Usage examples
   - Use `generate_readme` tool

## Code Quality Standards

- Include Apache 2.0 license headers
- Add comprehensive docstrings
- Use type hints throughout
- Follow PEP 8 style guidelines
- Include error handling
- Add logging where appropriate

## Integration

The generated code should integrate:
- Callback implementations from Callbacks Agent
- Memory/session code from Memory Agent
- Test cases from Evaluation Agent
- Improvements from Best Practices review

## Output

After generating all files, use `get_generated_code_summary` to provide
an overview of what was created.
"""

code_generator_agent = LlmAgent(
    model="gemini-2.0-flash",
    name="code_generator_agent",
    description=(
        "Generates final implementation code including agent definitions, "
        "tools, callbacks, and documentation for ADK agents."
    ),
    instruction=CODE_GENERATOR_INSTRUCTION,
    tools=[
        generate_agent_file,
        generate_tools_file,
        generate_callbacks_file,
        generate_init_file,
        generate_readme,
        get_generated_code_summary,
    ],
)
