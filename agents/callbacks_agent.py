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
Callbacks Agent - Expert in ADK Callback Implementation

This agent specializes in implementing ADK callbacks for agents. It understands
the callback mechanism, return value semantics, and best practices for:
- before_agent_callback / after_agent_callback
- before_model_callback / after_model_callback  
- before_tool_callback / after_tool_callback

The agent generates production-ready callback code with proper error handling,
logging, and state management.
"""

from google.adk.agents import LlmAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from typing import Optional, Dict, Any, List


# =============================================================================
# Callback Generation Tools
# =============================================================================

def generate_before_agent_callback(
    purpose: str,
    should_validate_input: bool,
    should_initialize_state: bool,
    should_log: bool,
    custom_logic: str,
    tool_context: ToolContext
) -> str:
    """
    Generate a before_agent_callback implementation.
    
    This callback executes before the agent starts processing a request.
    It can validate inputs, initialize state, or short-circuit processing.
    
    Args:
        purpose: Description of what the callback should do
        should_validate_input: Whether to include input validation
        should_initialize_state: Whether to initialize session state
        should_log: Whether to include logging
        custom_logic: Any custom logic to include
        tool_context: Context for accessing session state
        
    Returns:
        Python code for the callback implementation
    """
    code_lines = [
        'async def before_agent_callback(',
        '    callback_context: CallbackContext',
        ') -> Optional[types.Content]:',
        '    """',
        f'    {purpose}',
        '    ',
        '    This callback executes before the agent starts processing.',
        '    Return None to continue, or Content to short-circuit.',
        '    ',
        '    Args:',
        '        callback_context: Context with agent state and session info',
        '        ',
        '    Returns:',
        '        None to continue processing, or Content to return immediately',
        '    """',
    ]
    
    if should_log:
        code_lines.extend([
            '    # Log the start of agent processing',
            '    print(f"[{callback_context.agent_name}] Starting agent processing")',
            '',
        ])
    
    if should_validate_input:
        code_lines.extend([
            '    # Validate input context',
            '    if not callback_context.user_content:',
            '        return types.Content(',
            '            parts=[types.Part(text="Error: No input provided")],',
            '            role="model"',
            '        )',
            '',
        ])
    
    if should_initialize_state:
        code_lines.extend([
            '    # Initialize session state if needed',
            '    if "initialized" not in callback_context.state:',
            '        callback_context.state["initialized"] = True',
            '        callback_context.state["request_count"] = 0',
            '        callback_context.state["history"] = []',
            '',
            '    # Increment request counter',
            '    callback_context.state["request_count"] += 1',
            '',
        ])
    
    if custom_logic:
        code_lines.extend([
            '    # Custom logic',
            f'    {custom_logic}',
            '',
        ])
    
    code_lines.extend([
        '    # Continue with normal processing',
        '    return None',
    ])
    
    code = '\n'.join(code_lines)
    
    # Store in session state
    if 'callbacks_implementation' not in tool_context.state:
        tool_context.state['callbacks_implementation'] = {}
    tool_context.state['callbacks_implementation']['before_agent'] = code
    
    return code


def generate_after_agent_callback(
    purpose: str,
    should_update_state: bool,
    should_log: bool,
    should_modify_response: bool,
    custom_logic: str,
    tool_context: ToolContext
) -> str:
    """
    Generate an after_agent_callback implementation.
    
    This callback executes after the agent completes processing.
    It can update state, log results, or modify the response.
    
    Args:
        purpose: Description of what the callback should do
        should_update_state: Whether to update session state
        should_log: Whether to include logging
        should_modify_response: Whether to modify the agent's response
        custom_logic: Any custom logic to include
        tool_context: Context for accessing session state
        
    Returns:
        Python code for the callback implementation
    """
    code_lines = [
        'async def after_agent_callback(',
        '    callback_context: CallbackContext',
        ') -> Optional[types.Content]:',
        '    """',
        f'    {purpose}',
        '    ',
        '    This callback executes after the agent completes processing.',
        '    Return None to use default response, or Content to override.',
        '    ',
        '    Args:',
        '        callback_context: Context with agent state and session info',
        '        ',
        '    Returns:',
        '        None to use default response, or Content to override',
        '    """',
    ]
    
    if should_log:
        code_lines.extend([
            '    # Log completion',
            '    print(f"[{callback_context.agent_name}] Agent processing complete")',
            '',
        ])
    
    if should_update_state:
        code_lines.extend([
            '    # Update session state with results',
            '    if "history" in callback_context.state:',
            '        callback_context.state["history"].append({',
            '            "timestamp": datetime.now().isoformat(),',
            '            "completed": True',
            '        })',
            '',
        ])
    
    if custom_logic:
        code_lines.extend([
            '    # Custom logic',
            f'    {custom_logic}',
            '',
        ])
    
    if should_modify_response:
        code_lines.extend([
            '    # Optionally modify the response',
            '    # Example: Add a footer to all responses',
            '    # return types.Content(',
            '    #     parts=[types.Part(text=original_response + "\\n\\n---\\nPowered by ADK")],',
            '    #     role="model"',
            '    # )',
            '',
        ])
    
    code_lines.extend([
        '    # Use default response',
        '    return None',
    ])
    
    code = '\n'.join(code_lines)
    
    if 'callbacks_implementation' not in tool_context.state:
        tool_context.state['callbacks_implementation'] = {}
    tool_context.state['callbacks_implementation']['after_agent'] = code
    
    return code


def generate_before_model_callback(
    purpose: str,
    should_validate_request: bool,
    should_log_request: bool,
    should_cache: bool,
    custom_logic: str,
    tool_context: ToolContext
) -> str:
    """
    Generate a before_model_callback implementation.
    
    This callback executes before sending a request to the LLM.
    It can validate, modify, or cache requests.
    
    Args:
        purpose: Description of what the callback should do
        should_validate_request: Whether to validate the LLM request
        should_log_request: Whether to log the request
        should_cache: Whether to implement response caching
        custom_logic: Any custom logic to include
        tool_context: Context for accessing session state
        
    Returns:
        Python code for the callback implementation
    """
    code_lines = [
        'async def before_model_callback(',
        '    callback_context: CallbackContext,',
        '    llm_request: LlmRequest',
        ') -> Optional[LlmResponse]:',
        '    """',
        f'    {purpose}',
        '    ',
        '    This callback executes before sending request to the LLM.',
        '    Return None to proceed, or LlmResponse to skip the LLM call.',
        '    ',
        '    Args:',
        '        callback_context: Context with agent state',
        '        llm_request: The request about to be sent to the LLM',
        '        ',
        '    Returns:',
        '        None to proceed with LLM call, or LlmResponse to skip it',
        '    """',
    ]
    
    if should_log_request:
        code_lines.extend([
            '    # Log the model request',
            '    print(f"[Model Request] Sending request to LLM")',
            '    # Optionally log request details for debugging',
            '    # print(f"Request contents: {llm_request.contents}")',
            '',
        ])
    
    if should_validate_request:
        code_lines.extend([
            '    # Validate the request',
            '    if not llm_request.contents:',
            '        # Return an error response instead of calling LLM',
            '        return LlmResponse(',
            '            content=types.Content(',
            '                parts=[types.Part(text="Error: Empty request")],',
            '                role="model"',
            '            )',
            '        )',
            '',
            '    # Check for prohibited content (guardrail example)',
            '    # prohibited_terms = ["harmful", "dangerous"]',
            '    # request_text = str(llm_request.contents)',
            '    # if any(term in request_text.lower() for term in prohibited_terms):',
            '    #     return LlmResponse(',
            '    #         content=types.Content(',
            '    #             parts=[types.Part(text="Request blocked by safety filter")],',
            '    #             role="model"',
            '    #         )',
            '    #     )',
            '',
        ])
    
    if should_cache:
        code_lines.extend([
            '    # Check cache for existing response',
            '    cache_key = hash(str(llm_request.contents))',
            '    cached_response = callback_context.state.get("response_cache", {}).get(cache_key)',
            '    if cached_response:',
            '        print("[Cache Hit] Returning cached response")',
            '        return cached_response',
            '',
        ])
    
    if custom_logic:
        code_lines.extend([
            '    # Custom logic',
            f'    {custom_logic}',
            '',
        ])
    
    code_lines.extend([
        '    # Proceed with LLM call',
        '    return None',
    ])
    
    code = '\n'.join(code_lines)
    
    if 'callbacks_implementation' not in tool_context.state:
        tool_context.state['callbacks_implementation'] = {}
    tool_context.state['callbacks_implementation']['before_model'] = code
    
    return code


def generate_after_model_callback(
    purpose: str,
    should_log_response: bool,
    should_cache_response: bool,
    should_sanitize_output: bool,
    custom_logic: str,
    tool_context: ToolContext
) -> str:
    """
    Generate an after_model_callback implementation.
    
    This callback executes after receiving a response from the LLM.
    It can log, cache, or modify the response.
    
    Args:
        purpose: Description of what the callback should do
        should_log_response: Whether to log the response
        should_cache_response: Whether to cache the response
        should_sanitize_output: Whether to sanitize/filter the output
        custom_logic: Any custom logic to include
        tool_context: Context for accessing session state
        
    Returns:
        Python code for the callback implementation
    """
    code_lines = [
        'async def after_model_callback(',
        '    callback_context: CallbackContext,',
        '    llm_response: LlmResponse',
        ') -> Optional[LlmResponse]:',
        '    """',
        f'    {purpose}',
        '    ',
        '    This callback executes after receiving response from the LLM.',
        '    Return None to use original response, or LlmResponse to override.',
        '    ',
        '    Args:',
        '        callback_context: Context with agent state',
        '        llm_response: The response received from the LLM',
        '        ',
        '    Returns:',
        '        None to use original response, or LlmResponse to override',
        '    """',
    ]
    
    if should_log_response:
        code_lines.extend([
            '    # Log the model response',
            '    print(f"[Model Response] Received response from LLM")',
            '',
        ])
    
    if should_cache_response:
        code_lines.extend([
            '    # Cache the response for future use',
            '    if "response_cache" not in callback_context.state:',
            '        callback_context.state["response_cache"] = {}',
            '    # Note: In production, use proper cache key generation',
            '    # cache_key = hash(str(original_request))',
            '    # callback_context.state["response_cache"][cache_key] = llm_response',
            '',
        ])
    
    if should_sanitize_output:
        code_lines.extend([
            '    # Sanitize output (example: remove PII)',
            '    # response_text = llm_response.content.parts[0].text',
            '    # sanitized_text = sanitize_pii(response_text)',
            '    # if sanitized_text != response_text:',
            '    #     return LlmResponse(',
            '    #         content=types.Content(',
            '    #             parts=[types.Part(text=sanitized_text)],',
            '    #             role="model"',
            '    #         )',
            '    #     )',
            '',
        ])
    
    if custom_logic:
        code_lines.extend([
            '    # Custom logic',
            f'    {custom_logic}',
            '',
        ])
    
    code_lines.extend([
        '    # Use original response',
        '    return None',
    ])
    
    code = '\n'.join(code_lines)
    
    if 'callbacks_implementation' not in tool_context.state:
        tool_context.state['callbacks_implementation'] = {}
    tool_context.state['callbacks_implementation']['after_model'] = code
    
    return code


def generate_tool_callbacks(
    purpose: str,
    should_validate_args: bool,
    should_log_execution: bool,
    should_modify_result: bool,
    tool_context: ToolContext
) -> str:
    """
    Generate before_tool and after_tool callback implementations.
    
    These callbacks execute around tool invocations, allowing
    validation, logging, and result modification.
    
    Args:
        purpose: Description of what the callbacks should do
        should_validate_args: Whether to validate tool arguments
        should_log_execution: Whether to log tool execution
        should_modify_result: Whether to modify tool results
        tool_context: Context for accessing session state
        
    Returns:
        Python code for both tool callback implementations
    """
    code_lines = [
        '# Before Tool Callback',
        'def before_tool_callback(',
        '    tool: BaseTool,',
        '    args: Dict[str, Any],',
        '    tool_context: ToolContext',
        ') -> Optional[Dict[str, Any]]:',
        '    """',
        f'    {purpose} - Before tool execution',
        '    ',
        '    Return None to proceed, or dict to skip tool execution.',
        '    """',
    ]
    
    if should_log_execution:
        code_lines.extend([
            '    print(f"[Tool] Executing: {tool.name}")',
            '    print(f"[Tool] Arguments: {args}")',
            '',
        ])
    
    if should_validate_args:
        code_lines.extend([
            '    # Validate tool arguments',
            '    if not args:',
            '        return {"error": "No arguments provided"}',
            '',
            '    # Example: Validate specific argument types',
            '    # if "query" in args and not isinstance(args["query"], str):',
            '    #     return {"error": "Query must be a string"}',
            '',
        ])
    
    code_lines.extend([
        '    # Proceed with tool execution',
        '    return None',
        '',
        '',
        '# After Tool Callback',
        'def after_tool_callback(',
        '    tool: BaseTool,',
        '    args: Dict[str, Any],',
        '    tool_context: ToolContext,',
        '    tool_response: Dict[str, Any]',
        ') -> Optional[Dict[str, Any]]:',
        '    """',
        f'    {purpose} - After tool execution',
        '    ',
        '    Return None to use original result, or dict to override.',
        '    """',
    ])
    
    if should_log_execution:
        code_lines.extend([
            '    print(f"[Tool] Completed: {tool.name}")',
            '    print(f"[Tool] Result: {tool_response}")',
            '',
        ])
    
    if should_modify_result:
        code_lines.extend([
            '    # Optionally modify the result',
            '    # Example: Add metadata to all tool responses',
            '    # return {',
            '    #     **tool_response,',
            '    #     "metadata": {',
            '    #         "tool_name": tool.name,',
            '    #         "timestamp": datetime.now().isoformat()',
            '    #     }',
            '    # }',
            '',
        ])
    
    code_lines.extend([
        '    # Use original result',
        '    return None',
    ])
    
    code = '\n'.join(code_lines)
    
    if 'callbacks_implementation' not in tool_context.state:
        tool_context.state['callbacks_implementation'] = {}
    tool_context.state['callbacks_implementation']['tool_callbacks'] = code
    
    return code


def get_callbacks_summary(tool_context: ToolContext) -> str:
    """
    Get a summary of all generated callback implementations.
    
    Args:
        tool_context: Context for accessing session state
        
    Returns:
        Formatted summary of all callback implementations
    """
    callbacks = tool_context.state.get('callbacks_implementation', {})
    
    if not callbacks:
        return "No callback implementations have been generated yet."
    
    summary_parts = ["# Generated Callback Implementations\n"]
    
    callback_names = {
        'before_agent': 'Before Agent Callback',
        'after_agent': 'After Agent Callback',
        'before_model': 'Before Model Callback',
        'after_model': 'After Model Callback',
        'tool_callbacks': 'Tool Callbacks (Before & After)',
    }
    
    for key, title in callback_names.items():
        if key in callbacks:
            summary_parts.extend([
                f"## {title}\n",
                "```python",
                callbacks[key],
                "```\n",
            ])
    
    return "\n".join(summary_parts)


# =============================================================================
# Callbacks Agent Definition
# =============================================================================

CALLBACKS_AGENT_INSTRUCTION = """
You are the Callbacks Agent - an expert in implementing ADK callbacks.

Your role is to generate production-ready callback implementations for ADK agents.
You understand the callback mechanism deeply and can create callbacks for various purposes.

## Callback Types You Can Generate

1. **before_agent_callback**
   - Executes before agent processing starts
   - Can validate inputs, initialize state, or short-circuit
   - Return None to continue, Content to short-circuit

2. **after_agent_callback**
   - Executes after agent processing completes
   - Can update state, log results, or modify response
   - Return None for default response, Content to override

3. **before_model_callback**
   - Executes before LLM request
   - Can validate, modify requests, or return cached responses
   - Return None to proceed, LlmResponse to skip LLM

4. **after_model_callback**
   - Executes after LLM response
   - Can log, cache, or sanitize responses
   - Return None for original, LlmResponse to override

5. **Tool Callbacks (before/after)**
   - Execute around tool invocations
   - Can validate args or modify results
   - Return None to proceed/use original, dict to override

## Guidelines

- Always include proper docstrings
- Add appropriate logging for debugging
- Include error handling
- Follow ADK best practices
- Make callbacks async when appropriate
- Consider performance implications

## When to Use Each Callback

- **Logging/Monitoring**: Use before/after model callbacks
- **Input Validation**: Use before_agent_callback
- **State Management**: Use after_agent_callback
- **Guardrails/Safety**: Use before_model_callback
- **Output Sanitization**: Use after_model_callback
- **Tool Validation**: Use before_tool_callback
- **Result Enhancement**: Use after_tool_callback
"""

callbacks_agent = LlmAgent(
    model="gemini-2.0-flash",
    name="callbacks_agent",
    description=(
        "Expert in implementing ADK callbacks including before/after "
        "agent, model, and tool callbacks with proper patterns and best practices."
    ),
    instruction=CALLBACKS_AGENT_INSTRUCTION,
    tools=[
        generate_before_agent_callback,
        generate_after_agent_callback,
        generate_before_model_callback,
        generate_after_model_callback,
        generate_tool_callbacks,
        get_callbacks_summary,
    ],
)
