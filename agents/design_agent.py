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
Design Agent - Generates Pseudocode and Flowcharts

This agent is responsible for creating design artifacts before implementation:
- Pseudocode: High-level algorithmic representation of agent logic
- Flowcharts: Visual Mermaid diagrams showing agent workflow
- Component Diagrams: Architecture diagrams showing agent structure

The design artifacts are presented to the user for approval before
proceeding with actual code generation.
"""

from google.adk.agents import LlmAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from typing import Optional, Dict, Any
import json


# =============================================================================
# Design Tools
# =============================================================================

def generate_pseudocode(
    agent_name: str,
    agent_purpose: str,
    tools_needed: list[str],
    has_callbacks: bool,
    has_memory: bool,
    tool_context: ToolContext
) -> str:
    """
    Generate pseudocode representation of the proposed agent.
    
    This tool creates a high-level algorithmic representation that shows
    the agent's logic flow without implementation details.
    
    Args:
        agent_name: Name of the agent to be created
        agent_purpose: Description of what the agent does
        tools_needed: List of tools the agent will use
        has_callbacks: Whether the agent needs custom callbacks
        has_memory: Whether the agent needs session/memory management
        tool_context: Context for accessing session state
        
    Returns:
        Pseudocode string representation of the agent
    """
    pseudocode_lines = [
        f"# Pseudocode for {agent_name}",
        f"# Purpose: {agent_purpose}",
        "",
        "AGENT Definition:",
        f"    NAME: {agent_name}",
        f"    MODEL: gemini-2.0-flash",
        "",
        "INITIALIZATION:",
        "    LOAD configuration",
        "    SETUP tools and capabilities",
    ]
    
    if has_memory:
        pseudocode_lines.extend([
            "    INITIALIZE session_service",
            "    INITIALIZE memory_service (if long-term storage needed)",
            "    LOAD previous session state (if exists)",
        ])
    
    if has_callbacks:
        pseudocode_lines.extend([
            "",
            "CALLBACKS:",
            "    BEFORE_AGENT:",
            "        LOG 'Agent starting'",
            "        VALIDATE input context",
            "        INITIALIZE tracking state",
            "        RETURN None (continue processing)",
            "",
            "    AFTER_AGENT:",
            "        LOG 'Agent completed'",
            "        UPDATE session state",
            "        RETURN None (use default response)",
            "",
            "    BEFORE_MODEL:",
            "        LOG 'Preparing LLM request'",
            "        VALIDATE request parameters",
            "        RETURN None (proceed with LLM call)",
            "",
            "    AFTER_MODEL:",
            "        LOG 'Received LLM response'",
            "        PROCESS response if needed",
            "        RETURN None (use original response)",
        ])
    
    pseudocode_lines.extend([
        "",
        "TOOLS:",
    ])
    
    for tool in tools_needed:
        pseudocode_lines.extend([
            f"    TOOL {tool}:",
            f"        FUNCTION: Execute {tool} logic",
            f"        INPUT: Tool-specific parameters",
            f"        OUTPUT: Tool result",
        ])
    
    pseudocode_lines.extend([
        "",
        "MAIN EXECUTION FLOW:",
        "    1. RECEIVE user input",
        "    2. ANALYZE intent and extract parameters",
        "    3. SELECT appropriate tool(s) based on intent",
        "    4. EXECUTE tool(s) and gather results",
        "    5. SYNTHESIZE response from results",
        "    6. RETURN formatted response to user",
    ])
    
    if has_memory:
        pseudocode_lines.extend([
            "",
            "STATE MANAGEMENT:",
            "    ON each interaction:",
            "        READ current session state",
            "        UPDATE state with new information",
            "        PERSIST state changes",
            "    ON session end:",
            "        SAVE important data to long-term memory",
        ])
    
    pseudocode_lines.extend([
        "",
        "ERROR HANDLING:",
        "    ON tool error:",
        "        LOG error details",
        "        ATTEMPT recovery or fallback",
        "        INFORM user if unrecoverable",
        "    ON LLM error:",
        "        RETRY with exponential backoff",
        "        FALLBACK to simpler response if needed",
        "",
        "END AGENT",
    ])
    
    pseudocode = "\n".join(pseudocode_lines)
    
    # Store in session state
    if 'design_artifacts' not in tool_context.state:
        tool_context.state['design_artifacts'] = {}
    tool_context.state['design_artifacts']['pseudocode'] = pseudocode
    
    return pseudocode


def generate_flowchart(
    agent_name: str,
    workflow_steps: list[str],
    decision_points: list[str],
    has_callbacks: bool,
    has_memory: bool,
    tool_context: ToolContext
) -> str:
    """
    Generate a Mermaid flowchart diagram for the agent workflow.
    
    This tool creates a visual representation of the agent's execution
    flow, including decision points and branching logic.
    
    Args:
        agent_name: Name of the agent
        workflow_steps: List of main workflow steps
        decision_points: List of decision points in the workflow
        has_callbacks: Whether to include callback nodes
        has_memory: Whether to include memory management nodes
        tool_context: Context for accessing session state
        
    Returns:
        Mermaid flowchart diagram as a string
    """
    flowchart_lines = [
        "```mermaid",
        "flowchart TD",
        f"    subgraph {agent_name}",
        "    A[User Input] --> B{Analyze Intent}",
    ]
    
    if has_callbacks:
        flowchart_lines.extend([
            "    B --> CB1[before_agent_callback]",
            "    CB1 --> C{Select Tool}",
        ])
    else:
        flowchart_lines.append("    B --> C{Select Tool}")
    
    # Add workflow steps as tool selections
    tool_nodes = []
    for i, step in enumerate(workflow_steps):
        node_id = f"T{i+1}"
        tool_nodes.append(node_id)
        flowchart_lines.append(f"    C -->|{step}| {node_id}[Execute {step}]")
    
    # Add decision points
    for i, decision in enumerate(decision_points):
        flowchart_lines.append(f"    {tool_nodes[i % len(tool_nodes)]} --> D{i+1}{{{decision}}}")
        flowchart_lines.append(f"    D{i+1} -->|Yes| P{i+1}[Process Result]")
        flowchart_lines.append(f"    D{i+1} -->|No| E{i+1}[Handle Error]")
    
    if has_memory:
        flowchart_lines.extend([
            "    P1 --> M1[Update Session State]",
            "    M1 --> M2{Save to Memory?}",
            "    M2 -->|Yes| M3[Persist to MemoryService]",
            "    M2 -->|No| R[Generate Response]",
            "    M3 --> R",
        ])
    else:
        flowchart_lines.append("    P1 --> R[Generate Response]")
    
    if has_callbacks:
        flowchart_lines.extend([
            "    R --> CB2[after_agent_callback]",
            "    CB2 --> Z[Return to User]",
        ])
    else:
        flowchart_lines.append("    R --> Z[Return to User]")
    
    flowchart_lines.extend([
        "    end",
        "```",
    ])
    
    flowchart = "\n".join(flowchart_lines)
    
    # Store in session state
    if 'design_artifacts' not in tool_context.state:
        tool_context.state['design_artifacts'] = {}
    tool_context.state['design_artifacts']['flowchart'] = flowchart
    
    return flowchart


def generate_component_diagram(
    agent_name: str,
    sub_agents: list[str],
    tools: list[str],
    services: list[str],
    tool_context: ToolContext
) -> str:
    """
    Generate a component diagram showing the agent's architecture.
    
    This tool creates a visual representation of the agent's components
    and their relationships.
    
    Args:
        agent_name: Name of the main agent
        sub_agents: List of sub-agent names
        tools: List of tool names
        services: List of service names (SessionService, MemoryService, etc.)
        tool_context: Context for accessing session state
        
    Returns:
        Mermaid component diagram as a string
    """
    diagram_lines = [
        "```mermaid",
        "graph TB",
        f"    subgraph {agent_name}_System",
        f"    ROOT[{agent_name}<br/>Root Agent]",
    ]
    
    # Add sub-agents
    if sub_agents:
        diagram_lines.append("    subgraph Sub_Agents")
        for i, sub_agent in enumerate(sub_agents):
            diagram_lines.append(f"    SA{i+1}[{sub_agent}]")
        diagram_lines.append("    end")
        for i in range(len(sub_agents)):
            diagram_lines.append(f"    ROOT --> SA{i+1}")
    
    # Add tools
    if tools:
        diagram_lines.append("    subgraph Tools")
        for i, tool in enumerate(tools):
            diagram_lines.append(f"    TOOL{i+1}[{tool}]")
        diagram_lines.append("    end")
        diagram_lines.append("    ROOT --> Tools")
    
    # Add services
    if services:
        diagram_lines.append("    subgraph Services")
        for i, service in enumerate(services):
            diagram_lines.append(f"    SVC{i+1}[({service})]")
        diagram_lines.append("    end")
        diagram_lines.append("    ROOT --> Services")
    
    diagram_lines.extend([
        "    end",
        "```",
    ])
    
    diagram = "\n".join(diagram_lines)
    
    # Store in session state
    if 'design_artifacts' not in tool_context.state:
        tool_context.state['design_artifacts'] = {}
    tool_context.state['design_artifacts']['component_diagram'] = diagram
    
    return diagram


def get_design_summary(tool_context: ToolContext) -> str:
    """
    Get a summary of all generated design artifacts.
    
    This tool retrieves all design artifacts from the session state
    and formats them for presentation to the user.
    
    Args:
        tool_context: Context for accessing session state
        
    Returns:
        Formatted summary of all design artifacts
    """
    artifacts = tool_context.state.get('design_artifacts', {})
    
    if not artifacts:
        return "No design artifacts have been generated yet."
    
    summary_parts = ["# Design Artifacts Summary\n"]
    
    if 'pseudocode' in artifacts:
        summary_parts.extend([
            "## Pseudocode\n",
            "```",
            artifacts['pseudocode'],
            "```\n",
        ])
    
    if 'flowchart' in artifacts:
        summary_parts.extend([
            "## Workflow Flowchart\n",
            artifacts['flowchart'],
            "\n",
        ])
    
    if 'component_diagram' in artifacts:
        summary_parts.extend([
            "## Component Diagram\n",
            artifacts['component_diagram'],
            "\n",
        ])
    
    summary_parts.append(
        "\n---\n"
        "**Please review the above design artifacts.**\n"
        "Do you approve this design, or would you like to request changes?"
    )
    
    return "\n".join(summary_parts)


# =============================================================================
# Callbacks
# =============================================================================

async def before_design_callback(callback_context: CallbackContext) -> Optional[types.Content]:
    """Log the start of design generation."""
    print("[Design Agent] Starting design artifact generation")
    return None


async def after_design_callback(callback_context: CallbackContext) -> Optional[types.Content]:
    """Log completion and verify artifacts were created."""
    print("[Design Agent] Completed design generation")
    artifacts = callback_context.state.get('design_artifacts', {})
    print(f"[Design Agent] Generated artifacts: {list(artifacts.keys())}")
    return None


# =============================================================================
# Design Agent Definition
# =============================================================================

DESIGN_AGENT_INSTRUCTION = """
You are the Design Agent - responsible for creating design artifacts before implementation.

Your role is to generate clear, comprehensive design documentation that helps users
understand what will be built before any code is written.

## Your Responsibilities

1. **Pseudocode Generation**
   - Create high-level algorithmic representations
   - Show the logical flow without implementation details
   - Include initialization, main logic, and error handling
   - Use the `generate_pseudocode` tool

2. **Flowchart Creation**
   - Create Mermaid flowchart diagrams
   - Show decision points and branching logic
   - Include callback points if applicable
   - Use the `generate_flowchart` tool

3. **Component Diagrams**
   - Show the agent's architecture
   - Display relationships between components
   - Include sub-agents, tools, and services
   - Use the `generate_component_diagram` tool

4. **Design Summary**
   - Compile all artifacts for review
   - Present in a clear, organized format
   - Use the `get_design_summary` tool

## Guidelines

- Always generate ALL THREE types of artifacts (pseudocode, flowchart, component diagram)
- Make designs clear and understandable for non-technical users
- Include relevant details based on the requirements
- Ensure consistency across all artifacts
- After generating artifacts, always call `get_design_summary` to present them

## Output Format

When presenting designs:
1. Start with a brief overview of the proposed agent
2. Present the pseudocode
3. Show the flowchart
4. Display the component diagram
5. Ask for user approval or feedback
"""

design_agent = LlmAgent(
    model="gemini-2.0-flash",
    name="design_agent",
    description=(
        "Generates design artifacts including pseudocode, flowcharts, "
        "and component diagrams for proposed agent implementations."
    ),
    instruction=DESIGN_AGENT_INSTRUCTION,
    tools=[
        generate_pseudocode,
        generate_flowchart,
        generate_component_diagram,
        get_design_summary,
    ],
    before_agent_callback=before_design_callback,
    after_agent_callback=after_design_callback,
)
