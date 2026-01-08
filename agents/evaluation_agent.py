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
Evaluation Agent - Generates Test Cases and Evaluation Criteria

This agent specializes in creating evaluation artifacts for ADK agents:
- Test files (.test.json) for individual test cases
- Evaluation sets (.evalset.json) for comprehensive testing
- Trajectory expectations for multi-turn conversations
- Custom evaluation metrics
"""

from google.adk.agents import LlmAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from typing import Optional, Dict, Any, List
import json


# =============================================================================
# Evaluation Tools
# =============================================================================

def generate_test_case(
    test_name: str,
    test_description: str,
    user_input: str,
    expected_tool_calls: List[str],
    expected_response_contains: List[str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Generate a single test case for agent evaluation.
    
    This tool creates a test case in the ADK evaluation format
    that can be used to verify agent behavior.
    
    Args:
        test_name: Name of the test case
        test_description: Description of what the test verifies
        user_input: The user message to send to the agent
        expected_tool_calls: List of tool names expected to be called
        expected_response_contains: Keywords expected in the response
        tool_context: Context for accessing session state
        
    Returns:
        Test case in ADK format
    """
    test_case = {
        "name": test_name,
        "description": test_description,
        "input": {
            "messages": [
                {
                    "role": "user",
                    "content": user_input
                }
            ]
        },
        "expected": {
            "tool_calls": expected_tool_calls,
            "response_contains": expected_response_contains
        },
        "metadata": {
            "category": "functional",
            "priority": "high"
        }
    }
    
    # Store test case
    if 'evaluation' not in tool_context.state:
        tool_context.state['evaluation'] = {'test_cases': [], 'eval_sets': []}
    tool_context.state['evaluation']['test_cases'].append(test_case)
    
    return test_case


def generate_trajectory_test(
    test_name: str,
    conversation_turns: List[Dict[str, str]],
    expected_trajectory: List[Dict[str, Any]],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Generate a multi-turn trajectory test case.
    
    This tool creates a test case that verifies the agent's behavior
    across multiple conversation turns.
    
    Args:
        test_name: Name of the trajectory test
        conversation_turns: List of user/assistant message pairs
        expected_trajectory: Expected sequence of actions/responses
        tool_context: Context for accessing session state
        
    Returns:
        Trajectory test case
    """
    trajectory_test = {
        "name": test_name,
        "type": "trajectory",
        "conversation": conversation_turns,
        "expected_trajectory": expected_trajectory,
        "evaluation_criteria": {
            "trajectory_match": True,
            "allow_extra_steps": False,
            "order_matters": True
        }
    }
    
    if 'evaluation' not in tool_context.state:
        tool_context.state['evaluation'] = {'test_cases': [], 'eval_sets': []}
    tool_context.state['evaluation']['test_cases'].append(trajectory_test)
    
    return trajectory_test


def generate_eval_set(
    eval_set_name: str,
    eval_set_description: str,
    test_categories: List[str],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Generate a comprehensive evaluation set.
    
    This tool creates an evaluation set that groups multiple test cases
    for comprehensive agent testing.
    
    Args:
        eval_set_name: Name of the evaluation set
        eval_set_description: Description of the evaluation set
        test_categories: Categories of tests to include
        tool_context: Context for accessing session state
        
    Returns:
        Evaluation set configuration
    """
    # Get existing test cases
    existing_tests = tool_context.state.get('evaluation', {}).get('test_cases', [])
    
    eval_set = {
        "name": eval_set_name,
        "description": eval_set_description,
        "version": "1.0",
        "categories": test_categories,
        "test_cases": existing_tests,
        "configuration": {
            "parallel_execution": True,
            "timeout_seconds": 30,
            "retry_count": 2
        },
        "metrics": {
            "accuracy": {
                "description": "Percentage of tests passed",
                "threshold": 0.9
            },
            "tool_accuracy": {
                "description": "Correct tool selection rate",
                "threshold": 0.95
            },
            "response_quality": {
                "description": "Response relevance score",
                "threshold": 0.8
            }
        }
    }
    
    if 'evaluation' not in tool_context.state:
        tool_context.state['evaluation'] = {'test_cases': [], 'eval_sets': []}
    tool_context.state['evaluation']['eval_sets'].append(eval_set)
    
    return eval_set


def generate_test_file_content(
    agent_name: str,
    tool_context: ToolContext
) -> str:
    """
    Generate the content for a .test.json file.
    
    This tool creates the complete JSON content for an evaluation
    test file that can be used with ADK's evaluation framework.
    
    Args:
        agent_name: Name of the agent being tested
        tool_context: Context for accessing session state
        
    Returns:
        JSON string for the test file
    """
    evaluation = tool_context.state.get('evaluation', {})
    test_cases = evaluation.get('test_cases', [])
    
    test_file = {
        "$schema": "https://adk.dev/schemas/test-v1.json",
        "agent": agent_name,
        "version": "1.0",
        "tests": test_cases,
        "global_config": {
            "model": "gemini-2.0-flash",
            "temperature": 0,
            "max_tokens": 1024
        }
    }
    
    return json.dumps(test_file, indent=2)


def generate_evalset_file_content(
    agent_name: str,
    tool_context: ToolContext
) -> str:
    """
    Generate the content for a .evalset.json file.
    
    This tool creates the complete JSON content for an evaluation
    set file for comprehensive agent testing.
    
    Args:
        agent_name: Name of the agent being tested
        tool_context: Context for accessing session state
        
    Returns:
        JSON string for the evalset file
    """
    evaluation = tool_context.state.get('evaluation', {})
    eval_sets = evaluation.get('eval_sets', [])
    
    if not eval_sets:
        # Create a default eval set
        eval_sets = [{
            "name": f"{agent_name}_evaluation",
            "description": f"Comprehensive evaluation for {agent_name}",
            "test_cases": evaluation.get('test_cases', [])
        }]
    
    evalset_file = {
        "$schema": "https://adk.dev/schemas/evalset-v1.json",
        "agent": agent_name,
        "version": "1.0",
        "eval_sets": eval_sets,
        "evaluation_config": {
            "evaluator_model": "gemini-2.0-flash",
            "num_runs": 3,
            "aggregate_method": "majority"
        }
    }
    
    return json.dumps(evalset_file, indent=2)


def define_custom_metric(
    metric_name: str,
    metric_description: str,
    evaluation_prompt: str,
    score_range: List[int],
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Define a custom evaluation metric.
    
    This tool creates a custom metric that can be used to evaluate
    specific aspects of agent behavior.
    
    Args:
        metric_name: Name of the metric
        metric_description: Description of what the metric measures
        evaluation_prompt: Prompt for the evaluator LLM
        score_range: [min, max] score range
        tool_context: Context for accessing session state
        
    Returns:
        Custom metric definition
    """
    metric = {
        "name": metric_name,
        "description": metric_description,
        "type": "llm_judge",
        "config": {
            "evaluation_prompt": evaluation_prompt,
            "score_range": {
                "min": score_range[0],
                "max": score_range[1]
            },
            "rubric": {
                score_range[1]: "Excellent - Fully meets criteria",
                (score_range[0] + score_range[1]) // 2: "Average - Partially meets criteria",
                score_range[0]: "Poor - Does not meet criteria"
            }
        }
    }
    
    if 'evaluation' not in tool_context.state:
        tool_context.state['evaluation'] = {'test_cases': [], 'eval_sets': [], 'metrics': []}
    if 'metrics' not in tool_context.state['evaluation']:
        tool_context.state['evaluation']['metrics'] = []
    tool_context.state['evaluation']['metrics'].append(metric)
    
    return metric


def generate_sample_tests(
    agent_name: str,
    agent_purpose: str,
    tools: List[str],
    tool_context: ToolContext
) -> List[Dict[str, Any]]:
    """
    Generate sample test cases based on agent configuration.
    
    This tool automatically generates a set of sample test cases
    based on the agent's purpose and available tools.
    
    Args:
        agent_name: Name of the agent
        agent_purpose: Description of what the agent does
        tools: List of tools available to the agent
        tool_context: Context for accessing session state
        
    Returns:
        List of generated test cases
    """
    sample_tests = []
    
    # Basic functionality test
    sample_tests.append({
        "name": f"{agent_name}_basic_response",
        "description": "Verify agent responds to basic queries",
        "input": {
            "messages": [{"role": "user", "content": f"Hello, what can you help me with?"}]
        },
        "expected": {
            "response_contains": [agent_purpose.split()[0].lower()],
            "no_errors": True
        }
    })
    
    # Tool usage tests
    for tool in tools:
        sample_tests.append({
            "name": f"{agent_name}_uses_{tool}",
            "description": f"Verify agent correctly uses {tool} tool",
            "input": {
                "messages": [{"role": "user", "content": f"Please use the {tool} functionality"}]
            },
            "expected": {
                "tool_calls": [tool],
                "no_errors": True
            }
        })
    
    # Error handling test
    sample_tests.append({
        "name": f"{agent_name}_handles_invalid_input",
        "description": "Verify agent handles invalid input gracefully",
        "input": {
            "messages": [{"role": "user", "content": ""}]
        },
        "expected": {
            "no_errors": True,
            "response_type": "error_message"
        }
    })
    
    # Multi-turn conversation test
    sample_tests.append({
        "name": f"{agent_name}_multi_turn",
        "description": "Verify agent maintains context across turns",
        "type": "trajectory",
        "conversation": [
            {"role": "user", "content": "Remember that my name is Alice"},
            {"role": "user", "content": "What is my name?"}
        ],
        "expected": {
            "final_response_contains": ["Alice"],
            "maintains_context": True
        }
    })
    
    # Store test cases
    if 'evaluation' not in tool_context.state:
        tool_context.state['evaluation'] = {'test_cases': [], 'eval_sets': []}
    tool_context.state['evaluation']['test_cases'].extend(sample_tests)
    
    return sample_tests


def get_evaluation_summary(tool_context: ToolContext) -> str:
    """
    Get a summary of all generated evaluation artifacts.
    
    Args:
        tool_context: Context for accessing session state
        
    Returns:
        Formatted summary of evaluation artifacts
    """
    evaluation = tool_context.state.get('evaluation', {})
    
    if not evaluation:
        return "No evaluation artifacts have been generated yet."
    
    summary_parts = ["# Evaluation Artifacts Summary\n"]
    
    test_cases = evaluation.get('test_cases', [])
    eval_sets = evaluation.get('eval_sets', [])
    metrics = evaluation.get('metrics', [])
    
    summary_parts.extend([
        f"## Overview",
        f"- Test Cases: {len(test_cases)}",
        f"- Evaluation Sets: {len(eval_sets)}",
        f"- Custom Metrics: {len(metrics)}",
        "",
    ])
    
    if test_cases:
        summary_parts.extend([
            "## Test Cases",
            "",
        ])
        for tc in test_cases:
            summary_parts.append(f"- **{tc['name']}**: {tc.get('description', 'No description')}")
        summary_parts.append("")
    
    if eval_sets:
        summary_parts.extend([
            "## Evaluation Sets",
            "",
        ])
        for es in eval_sets:
            summary_parts.append(f"- **{es['name']}**: {es.get('description', 'No description')}")
        summary_parts.append("")
    
    if metrics:
        summary_parts.extend([
            "## Custom Metrics",
            "",
        ])
        for m in metrics:
            summary_parts.append(f"- **{m['name']}**: {m.get('description', 'No description')}")
        summary_parts.append("")
    
    return "\n".join(summary_parts)


# =============================================================================
# Evaluation Agent Definition
# =============================================================================

EVALUATION_AGENT_INSTRUCTION = """
You are the Evaluation Agent - an expert in creating test cases and evaluation criteria for ADK agents.

Your role is to generate comprehensive evaluation artifacts that ensure agent quality and reliability.

## Your Capabilities

1. **Test Case Generation**
   - Create individual test cases
   - Define expected behaviors
   - Specify tool call expectations
   - Use `generate_test_case` tool

2. **Trajectory Testing**
   - Create multi-turn conversation tests
   - Verify context maintenance
   - Test conversation flows
   - Use `generate_trajectory_test` tool

3. **Evaluation Sets**
   - Group related test cases
   - Define evaluation metrics
   - Configure test execution
   - Use `generate_eval_set` tool

4. **Custom Metrics**
   - Define custom evaluation criteria
   - Create LLM-judge prompts
   - Specify scoring rubrics
   - Use `define_custom_metric` tool

5. **Sample Test Generation**
   - Auto-generate tests from agent config
   - Cover basic functionality
   - Test tool usage
   - Use `generate_sample_tests` tool

## Test Categories

- **Functional Tests**: Verify correct behavior
- **Tool Tests**: Verify correct tool selection and usage
- **Error Handling**: Verify graceful error handling
- **Multi-turn**: Verify context maintenance
- **Edge Cases**: Verify handling of unusual inputs

## Evaluation Metrics

- **Accuracy**: Percentage of tests passed
- **Tool Accuracy**: Correct tool selection rate
- **Response Quality**: Relevance and helpfulness
- **Latency**: Response time
- **Safety**: Adherence to safety guidelines

## Best Practices

1. Test both happy paths and error cases
2. Include multi-turn conversation tests
3. Test all available tools
4. Define clear expected outcomes
5. Use appropriate metrics for the use case
6. Include edge cases and boundary conditions

## Output Formats

- `.test.json`: Individual test cases
- `.evalset.json`: Evaluation sets with metrics
- Use `generate_test_file_content` and `generate_evalset_file_content`
"""

evaluation_agent = LlmAgent(
    model="gemini-2.0-flash",
    name="evaluation_agent",
    description=(
        "Generates test cases, evaluation sets, and custom metrics "
        "for comprehensive ADK agent testing and quality assurance."
    ),
    instruction=EVALUATION_AGENT_INSTRUCTION,
    tools=[
        generate_test_case,
        generate_trajectory_test,
        generate_eval_set,
        generate_test_file_content,
        generate_evalset_file_content,
        define_custom_metric,
        generate_sample_tests,
        get_evaluation_summary,
    ],
)
