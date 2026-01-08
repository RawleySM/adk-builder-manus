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
Orchestrator Tools

This module provides tools used by the main orchestrator agent to manage
the agent building workflow, including requirements analysis, user approval,
and final output compilation.
"""

from google.adk.tools.tool_context import ToolContext
from typing import Dict, Any, List
import json


def analyze_requirements(
    user_request: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Analyze and structure user requirements for a new agent.
    
    This tool parses the user's natural language request and extracts
    structured requirements that can be used by other agents.
    
    Args:
        user_request: The user's description of what agent they want to build
        tool_context: Context for accessing session state
        
    Returns:
        Structured requirements dictionary
    """
    # Initialize requirements structure
    requirements = {
        "raw_request": user_request,
        "agent_name": "",
        "agent_purpose": "",
        "tools_needed": [],
        "callbacks_needed": {
            "before_agent": False,
            "after_agent": False,
            "before_model": False,
            "after_model": False,
            "before_tool": False,
            "after_tool": False,
        },
        "memory_needed": {
            "session_state": False,
            "long_term_memory": False,
        },
        "sub_agents": [],
        "workflow_type": "single",  # single, sequential, parallel
        "evaluation_criteria": [],
        "additional_notes": [],
    }
    
    # Simple keyword-based analysis (in production, this would use NLP)
    request_lower = user_request.lower()
    
    # Detect callback needs
    if any(word in request_lower for word in ["callback", "hook", "intercept", "before", "after"]):
        requirements["callbacks_needed"]["before_agent"] = True
        requirements["callbacks_needed"]["after_agent"] = True
    
    if any(word in request_lower for word in ["log", "logging", "track", "monitor"]):
        requirements["callbacks_needed"]["before_model"] = True
        requirements["callbacks_needed"]["after_model"] = True
    
    if any(word in request_lower for word in ["validate", "guard", "filter"]):
        requirements["callbacks_needed"]["before_tool"] = True
        requirements["callbacks_needed"]["after_tool"] = True
    
    # Detect memory needs
    if any(word in request_lower for word in ["remember", "memory", "state", "session", "persist", "store"]):
        requirements["memory_needed"]["session_state"] = True
    
    if any(word in request_lower for word in ["long-term", "history", "past", "previous"]):
        requirements["memory_needed"]["long_term_memory"] = True
    
    # Detect workflow type
    if any(word in request_lower for word in ["sequential", "step by step", "in order"]):
        requirements["workflow_type"] = "sequential"
    elif any(word in request_lower for word in ["parallel", "simultaneous", "concurrent"]):
        requirements["workflow_type"] = "parallel"
    
    # Store in session state
    tool_context.state['requirements'] = requirements
    tool_context.state['workflow_state'] = {
        'phase': 'requirements_analyzed',
        'design_approved': False,
        'artifacts': {},
        'reviews': [],
    }
    
    return requirements


def request_user_approval(
    design_summary: str,
    approval_type: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Request user approval for design artifacts or implementation.
    
    This tool presents the design to the user and records their response.
    The workflow should pause until approval is received.
    
    Args:
        design_summary: Summary of the design to be approved
        approval_type: Type of approval ("design", "implementation", "final")
        tool_context: Context for accessing session state
        
    Returns:
        Approval request status and instructions
    """
    approval_request = {
        "status": "pending_approval",
        "approval_type": approval_type,
        "message": f"""
## Approval Required: {approval_type.title()}

{design_summary}

---

### Please Review and Respond

To proceed, please indicate one of the following:
- **APPROVE**: Type "approve" or "yes" to proceed with implementation
- **MODIFY**: Describe what changes you'd like to see
- **REJECT**: Type "reject" or "no" to cancel and start over

**Your response is required before we can proceed.**
""",
        "instructions": [
            "Review the design artifacts above",
            "Consider if they meet your requirements",
            "Respond with approval, modification requests, or rejection",
        ],
    }
    
    # Update workflow state
    if 'workflow_state' in tool_context.state:
        tool_context.state['workflow_state']['phase'] = f'awaiting_{approval_type}_approval'
        tool_context.state['workflow_state']['pending_approval'] = approval_request
    
    return approval_request


def record_approval_response(
    response: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Record the user's approval response.
    
    This tool processes the user's response to an approval request
    and updates the workflow state accordingly.
    
    Args:
        response: The user's response (approve/modify/reject)
        tool_context: Context for accessing session state
        
    Returns:
        Updated workflow status
    """
    response_lower = response.lower().strip()
    
    workflow_state = tool_context.state.get('workflow_state', {})
    
    if response_lower in ['approve', 'approved', 'yes', 'ok', 'proceed']:
        workflow_state['design_approved'] = True
        workflow_state['phase'] = 'implementation'
        result = {
            "status": "approved",
            "message": "Design approved! Proceeding with implementation.",
            "next_step": "specialist_agents",
        }
    elif response_lower in ['reject', 'rejected', 'no', 'cancel']:
        workflow_state['design_approved'] = False
        workflow_state['phase'] = 'cancelled'
        result = {
            "status": "rejected",
            "message": "Design rejected. Please provide new requirements.",
            "next_step": "restart",
        }
    else:
        # Treat as modification request
        workflow_state['design_approved'] = False
        workflow_state['phase'] = 'design_revision'
        workflow_state['modification_request'] = response
        result = {
            "status": "modification_requested",
            "message": "Modification requested. Revising design.",
            "modifications": response,
            "next_step": "revise_design",
        }
    
    tool_context.state['workflow_state'] = workflow_state
    
    return result


def compile_final_output(
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Compile all generated artifacts into the final output.
    
    This tool aggregates all design artifacts, generated code,
    reviews, and test cases into a comprehensive final package.
    
    Args:
        tool_context: Context for accessing session state
        
    Returns:
        Complete compilation of all generated artifacts
    """
    state = tool_context.state
    
    final_output = {
        "status": "complete",
        "requirements": state.get('requirements', {}),
        "design_artifacts": state.get('design_artifacts', {}),
        "generated_code": state.get('generated_code', {}),
        "callbacks_implementation": state.get('callbacks_implementation', {}),
        "memory_implementation": state.get('memory_implementation', {}),
        "reviews": state.get('reviews', []),
        "evaluation": state.get('evaluation', {}),
        "files_to_create": [],
    }
    
    # Compile list of files to create
    agent_name = state.get('requirements', {}).get('agent_name', 'new_agent')
    
    final_output['files_to_create'] = [
        {
            "path": f"{agent_name}/__init__.py",
            "description": "Package initialization file",
        },
        {
            "path": f"{agent_name}/agent.py",
            "description": "Main agent definition",
        },
        {
            "path": f"{agent_name}/tools.py",
            "description": "Tool implementations",
        },
        {
            "path": f"{agent_name}/callbacks.py",
            "description": "Callback implementations",
        },
        {
            "path": f"{agent_name}/README.md",
            "description": "Documentation",
        },
        {
            "path": f"{agent_name}/tests/test_agent.py",
            "description": "Unit tests",
        },
        {
            "path": f"{agent_name}/tests/evaluation.test.json",
            "description": "Evaluation test cases",
        },
    ]
    
    # Update workflow state
    if 'workflow_state' in state:
        state['workflow_state']['phase'] = 'complete'
        state['workflow_state']['final_output'] = final_output
    
    return final_output


def get_workflow_status(tool_context: ToolContext) -> Dict[str, Any]:
    """
    Get the current status of the agent building workflow.
    
    This tool provides a summary of the current workflow state,
    including completed phases and pending actions.
    
    Args:
        tool_context: Context for accessing session state
        
    Returns:
        Current workflow status
    """
    workflow_state = tool_context.state.get('workflow_state', {
        'phase': 'not_started',
        'design_approved': False,
        'artifacts': {},
        'reviews': [],
    })
    
    phases = [
        ('requirements_analysis', 'Requirements Analysis'),
        ('requirements_analyzed', 'Requirements Analyzed'),
        ('design_generation', 'Design Generation'),
        ('awaiting_design_approval', 'Awaiting Design Approval'),
        ('design_revision', 'Design Revision'),
        ('implementation', 'Implementation'),
        ('specialist_callbacks', 'Callbacks Implementation'),
        ('specialist_memory', 'Memory Implementation'),
        ('review', 'Code Review'),
        ('evaluation', 'Evaluation Generation'),
        ('complete', 'Complete'),
        ('cancelled', 'Cancelled'),
    ]
    
    current_phase = workflow_state.get('phase', 'not_started')
    
    status = {
        "current_phase": current_phase,
        "design_approved": workflow_state.get('design_approved', False),
        "artifacts_generated": list(workflow_state.get('artifacts', {}).keys()),
        "reviews_completed": len(workflow_state.get('reviews', [])),
        "phase_descriptions": {code: desc for code, desc in phases},
        "next_actions": [],
    }
    
    # Determine next actions based on current phase
    if current_phase == 'not_started':
        status['next_actions'] = ['Analyze user requirements']
    elif current_phase == 'requirements_analyzed':
        status['next_actions'] = ['Generate design artifacts']
    elif current_phase == 'awaiting_design_approval':
        status['next_actions'] = ['Wait for user approval']
    elif current_phase == 'design_revision':
        status['next_actions'] = ['Revise design based on feedback']
    elif current_phase == 'implementation':
        status['next_actions'] = ['Run specialist agents', 'Generate code']
    elif current_phase == 'review':
        status['next_actions'] = ['Run review agents']
    elif current_phase == 'evaluation':
        status['next_actions'] = ['Generate evaluation tests']
    elif current_phase == 'complete':
        status['next_actions'] = ['Deliver final output to user']
    
    return status
