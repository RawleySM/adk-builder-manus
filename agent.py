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
ADK Agent Builder - Main Orchestrator Agent

This module defines the root orchestrator agent that coordinates the entire
agent building workflow. It manages sub-agents for design, implementation,
review, and evaluation of new ADK-based agents.

The workflow follows these steps:
1. Analyze user requirements
2. Generate pseudocode and flowcharts (Design Agent)
3. Request user approval before implementation
4. Invoke specialist agents (Callbacks, Memory Sessions)
5. Run review agents (Best Practices, Evaluation)
6. Generate final implementation (Code Generator)
"""

from google.adk.agents import LlmAgent, SequentialAgent, ParallelAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmResponse, LlmRequest
from google.genai import types
from typing import Optional

from agents.design_agent import design_agent
from agents.callbacks_agent import callbacks_agent
from agents.memory_agent import memory_agent
from agents.best_practices_agent import best_practices_agent
from agents.evaluation_agent import evaluation_agent
from agents.code_generator_agent import code_generator_agent

from tools.orchestrator_tools import (
    analyze_requirements,
    request_user_approval,
    compile_final_output,
    get_workflow_status,
)


# =============================================================================
# Callback Implementations
# =============================================================================

async def before_orchestrator_callback(
    callback_context: CallbackContext
) -> Optional[types.Content]:
    """
    Callback executed before the orchestrator agent starts processing.
    
    This callback:
    - Initializes the workflow state
    - Logs the start of a new agent building request
    - Validates that required context is available
    
    Args:
        callback_context: Context object containing agent state and session info
        
    Returns:
        None to continue normal processing, or Content to short-circuit
    """
    print(f"[Orchestrator] Starting new agent building request")
    
    # Initialize workflow state if not present
    if 'workflow_state' not in callback_context.state:
        callback_context.state['workflow_state'] = {
            'phase': 'requirements_analysis',
            'design_approved': False,
            'artifacts': {},
            'reviews': [],
        }
    
    return None


async def after_orchestrator_callback(
    callback_context: CallbackContext
) -> Optional[types.Content]:
    """
    Callback executed after the orchestrator agent completes processing.
    
    This callback:
    - Logs the completion of the current phase
    - Updates workflow state
    - Prepares summary for user
    
    Args:
        callback_context: Context object containing agent state and session info
        
    Returns:
        None to use default response, or Content to override
    """
    print(f"[Orchestrator] Completed processing phase")
    
    workflow_state = callback_context.state.get('workflow_state', {})
    current_phase = workflow_state.get('phase', 'unknown')
    
    print(f"[Orchestrator] Current phase: {current_phase}")
    
    return None


async def before_model_callback(
    callback_context: CallbackContext,
    llm_request: LlmRequest
) -> Optional[LlmResponse]:
    """
    Callback executed before sending request to the LLM.
    
    This callback:
    - Logs the model request for debugging
    - Can modify the request if needed
    - Can short-circuit with cached response
    
    Args:
        callback_context: Context object containing agent state
        llm_request: The request about to be sent to the LLM
        
    Returns:
        None to proceed with LLM call, or LlmResponse to skip it
    """
    print(f"[Orchestrator] Preparing model request")
    return None


async def after_model_callback(
    callback_context: CallbackContext,
    llm_response: LlmResponse
) -> Optional[LlmResponse]:
    """
    Callback executed after receiving response from the LLM.
    
    This callback:
    - Logs the model response
    - Can modify or filter the response
    - Updates metrics/analytics
    
    Args:
        callback_context: Context object containing agent state
        llm_response: The response received from the LLM
        
    Returns:
        None to use original response, or LlmResponse to override
    """
    print(f"[Orchestrator] Received model response")
    return None


# =============================================================================
# Workflow Agents
# =============================================================================

# Sequential agent for specialist implementation
specialist_workflow = SequentialAgent(
    name="specialist_workflow",
    description="Sequential workflow for specialist agents that implement specific features",
    sub_agents=[callbacks_agent, memory_agent],
)

# Parallel agent for review processes
review_workflow = ParallelAgent(
    name="review_workflow", 
    description="Parallel workflow for review agents that can run simultaneously",
    sub_agents=[best_practices_agent, evaluation_agent],
)


# =============================================================================
# Main Orchestrator Agent
# =============================================================================

ORCHESTRATOR_INSTRUCTION = """
You are the ADK Agent Builder Orchestrator - an expert system for building Google ADK-based agents.

Your role is to coordinate the entire agent building workflow:

## Workflow Phases

### Phase 1: Requirements Analysis
When a user requests a new agent, analyze their requirements:
- What is the agent's purpose?
- What tools does it need?
- Does it need callbacks? (before/after agent, model, tool)
- Does it need session/memory management?
- What are the success criteria?

Use the `analyze_requirements` tool to structure the requirements.

### Phase 2: Design Generation
After analyzing requirements, delegate to the Design Agent to generate:
- Pseudocode representation of the agent logic
- Mermaid flowchart showing the agent's workflow
- Component diagram showing agent structure

### Phase 3: User Approval (CRITICAL)
**IMPORTANT**: You MUST present the design artifacts to the user and request approval
before proceeding with implementation. Use the `request_user_approval` tool.

If the user requests changes, go back to Phase 2 with the feedback.
Only proceed to Phase 4 after explicit user approval.

### Phase 4: Specialist Implementation
Based on the approved design, invoke the appropriate specialist agents:
- Callbacks Agent: If the agent needs custom callbacks
- Memory Sessions Agent: If the agent needs state/memory management

### Phase 5: Review & Evaluation
Run the review agents to ensure quality:
- Best Practices Agent: Reviews code for ADK best practices
- Evaluation Agent: Generates test cases and evaluation criteria

### Phase 6: Final Compilation
Use the `compile_final_output` tool to aggregate all generated artifacts
and present the complete implementation to the user.

## Guidelines

1. Always start by understanding what the user wants to build
2. Generate design artifacts BEFORE any implementation
3. NEVER skip the user approval step
4. Provide clear explanations at each phase
5. If something is unclear, ask for clarification
6. Use the `get_workflow_status` tool to check current progress

## Response Format

When presenting designs for approval, format them clearly:
- Show pseudocode in code blocks
- Display flowcharts as Mermaid diagrams
- Explain the design decisions
- Ask explicitly for approval or feedback
"""

root_agent = LlmAgent(
    model="gemini-2.0-flash",
    name="adk_agent_builder",
    description=(
        "An expert system for building Google ADK-based agents. "
        "Coordinates design, implementation, review, and evaluation "
        "of new agents with user approval at key checkpoints."
    ),
    instruction=ORCHESTRATOR_INSTRUCTION,
    tools=[
        analyze_requirements,
        request_user_approval,
        compile_final_output,
        get_workflow_status,
    ],
    sub_agents=[
        design_agent,
        specialist_workflow,
        review_workflow,
        code_generator_agent,
    ],
    before_agent_callback=before_orchestrator_callback,
    after_agent_callback=after_orchestrator_callback,
    before_model_callback=before_model_callback,
    after_model_callback=after_model_callback,
)
