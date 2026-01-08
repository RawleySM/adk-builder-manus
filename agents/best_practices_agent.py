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
Best Practices Agent - Reviews Code for ADK Best Practices

This agent reviews generated code for adherence to Google ADK best practices,
coding standards, and common patterns. It identifies potential issues and
suggests improvements.
"""

from google.adk.agents import LlmAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from typing import Optional, Dict, Any, List


# =============================================================================
# Best Practices Rules
# =============================================================================

BEST_PRACTICES_RULES = {
    "agent_definition": [
        {
            "id": "AD001",
            "name": "Agent Name Convention",
            "description": "Agent names should be lowercase with underscores",
            "severity": "warning",
            "pattern": r"name=['\"]([A-Z])",
            "suggestion": "Use lowercase names like 'my_agent' instead of 'MyAgent'",
        },
        {
            "id": "AD002",
            "name": "Description Required",
            "description": "Agents should have a description",
            "severity": "error",
            "pattern": r"LlmAgent\([^)]*\)(?!.*description)",
            "suggestion": "Add a description parameter to help with agent routing",
        },
        {
            "id": "AD003",
            "name": "Instruction Clarity",
            "description": "Instructions should be clear and specific",
            "severity": "info",
            "pattern": None,
            "suggestion": "Use structured instructions with clear sections and examples",
        },
    ],
    "callbacks": [
        {
            "id": "CB001",
            "name": "Async Callbacks",
            "description": "Callbacks should be async when doing I/O",
            "severity": "warning",
            "pattern": r"def (before|after)_\w+_callback\(",
            "suggestion": "Use 'async def' for callbacks that may perform I/O operations",
        },
        {
            "id": "CB002",
            "name": "Callback Return Type",
            "description": "Callbacks should have proper return type hints",
            "severity": "info",
            "pattern": r"def \w+_callback\([^)]*\)(?!.*->)",
            "suggestion": "Add return type hints like '-> Optional[types.Content]'",
        },
        {
            "id": "CB003",
            "name": "Error Handling in Callbacks",
            "description": "Callbacks should handle exceptions gracefully",
            "severity": "warning",
            "pattern": None,
            "suggestion": "Wrap callback logic in try-except to prevent agent failures",
        },
    ],
    "tools": [
        {
            "id": "TL001",
            "name": "Tool Docstrings",
            "description": "Tools must have comprehensive docstrings",
            "severity": "error",
            "pattern": r"def \w+\([^)]*tool_context[^)]*\):\s*[^\"']",
            "suggestion": "Add docstrings with Args, Returns, and description",
        },
        {
            "id": "TL002",
            "name": "Tool Type Hints",
            "description": "Tool parameters should have type hints",
            "severity": "warning",
            "pattern": r"def \w+\([^:)]+\)",
            "suggestion": "Add type hints to all tool parameters",
        },
        {
            "id": "TL003",
            "name": "ToolContext Usage",
            "description": "Use ToolContext for state access",
            "severity": "info",
            "pattern": None,
            "suggestion": "Access state via tool_context.state instead of globals",
        },
    ],
    "state_management": [
        {
            "id": "SM001",
            "name": "State Initialization",
            "description": "Always check if state keys exist before accessing",
            "severity": "warning",
            "pattern": r"tool_context\.state\[['\"](\w+)['\"]\](?!\s*=)",
            "suggestion": "Use .get() or check 'key in state' before accessing",
        },
        {
            "id": "SM002",
            "name": "Immutable State Updates",
            "description": "Create new objects when updating state collections",
            "severity": "info",
            "pattern": r"\.state\[['\"](\w+)['\"]\]\.append\(",
            "suggestion": "Use state[key] = state[key] + [new_item] for immutability",
        },
    ],
    "security": [
        {
            "id": "SC001",
            "name": "No Hardcoded Secrets",
            "description": "API keys and secrets should not be hardcoded",
            "severity": "error",
            "pattern": r"(api_key|secret|password)\s*=\s*['\"][^'\"]+['\"]",
            "suggestion": "Use environment variables or secret management",
        },
        {
            "id": "SC002",
            "name": "Input Validation",
            "description": "Validate user inputs before processing",
            "severity": "warning",
            "pattern": None,
            "suggestion": "Add input validation in before_agent or before_tool callbacks",
        },
    ],
}


# =============================================================================
# Review Tools
# =============================================================================

def review_agent_definition(
    agent_code: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Review an agent definition for best practices.
    
    This tool analyzes the agent definition code and checks for
    adherence to ADK best practices.
    
    Args:
        agent_code: The agent definition code to review
        tool_context: Context for accessing session state
        
    Returns:
        Review results with findings and suggestions
    """
    findings = []
    
    # Check for agent name convention
    if "name=" in agent_code:
        import re
        name_match = re.search(r'name=["\']([^"\']+)["\']', agent_code)
        if name_match:
            name = name_match.group(1)
            if not name.islower() or ' ' in name:
                findings.append({
                    "rule_id": "AD001",
                    "severity": "warning",
                    "message": f"Agent name '{name}' should be lowercase with underscores",
                    "suggestion": f"Rename to '{name.lower().replace(' ', '_')}'",
                })
    
    # Check for description
    if "description=" not in agent_code and "LlmAgent(" in agent_code:
        findings.append({
            "rule_id": "AD002",
            "severity": "error",
            "message": "Agent is missing a description",
            "suggestion": "Add a description parameter to help with agent routing",
        })
    
    # Check for instruction
    if "instruction=" not in agent_code and "LlmAgent(" in agent_code:
        findings.append({
            "rule_id": "AD003",
            "severity": "warning",
            "message": "Agent is missing instructions",
            "suggestion": "Add detailed instructions to guide the agent's behavior",
        })
    
    # Check for model specification
    if "model=" not in agent_code and "LlmAgent(" in agent_code:
        findings.append({
            "rule_id": "AD004",
            "severity": "info",
            "message": "No model specified, will use default",
            "suggestion": "Explicitly specify model for clarity (e.g., 'gemini-2.0-flash')",
        })
    
    review_result = {
        "component": "agent_definition",
        "findings": findings,
        "passed": len([f for f in findings if f["severity"] == "error"]) == 0,
        "summary": {
            "errors": len([f for f in findings if f["severity"] == "error"]),
            "warnings": len([f for f in findings if f["severity"] == "warning"]),
            "info": len([f for f in findings if f["severity"] == "info"]),
        },
    }
    
    # Store review results
    if 'reviews' not in tool_context.state:
        tool_context.state['reviews'] = []
    tool_context.state['reviews'].append(review_result)
    
    return review_result


def review_callbacks(
    callback_code: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Review callback implementations for best practices.
    
    This tool analyzes callback code and checks for proper patterns,
    error handling, and return types.
    
    Args:
        callback_code: The callback code to review
        tool_context: Context for accessing session state
        
    Returns:
        Review results with findings and suggestions
    """
    findings = []
    
    # Check for async callbacks
    if "def before_" in callback_code or "def after_" in callback_code:
        if "async def" not in callback_code:
            findings.append({
                "rule_id": "CB001",
                "severity": "warning",
                "message": "Callbacks should be async for I/O operations",
                "suggestion": "Change 'def' to 'async def' for callbacks",
            })
    
    # Check for return type hints
    import re
    callback_defs = re.findall(r'(async )?def (\w+_callback)\([^)]*\)([^:]*)?:', callback_code)
    for async_kw, name, return_hint in callback_defs:
        if "->" not in (return_hint or ""):
            findings.append({
                "rule_id": "CB002",
                "severity": "info",
                "message": f"Callback '{name}' is missing return type hint",
                "suggestion": "Add '-> Optional[types.Content]' or appropriate return type",
            })
    
    # Check for error handling
    if "try:" not in callback_code and ("before_" in callback_code or "after_" in callback_code):
        findings.append({
            "rule_id": "CB003",
            "severity": "warning",
            "message": "Callbacks should include error handling",
            "suggestion": "Wrap callback logic in try-except blocks",
        })
    
    # Check for proper return statements
    if "return None" not in callback_code and "return types." not in callback_code:
        findings.append({
            "rule_id": "CB004",
            "severity": "info",
            "message": "Callbacks should explicitly return None or Content",
            "suggestion": "Add explicit 'return None' to continue normal processing",
        })
    
    review_result = {
        "component": "callbacks",
        "findings": findings,
        "passed": len([f for f in findings if f["severity"] == "error"]) == 0,
        "summary": {
            "errors": len([f for f in findings if f["severity"] == "error"]),
            "warnings": len([f for f in findings if f["severity"] == "warning"]),
            "info": len([f for f in findings if f["severity"] == "info"]),
        },
    }
    
    if 'reviews' not in tool_context.state:
        tool_context.state['reviews'] = []
    tool_context.state['reviews'].append(review_result)
    
    return review_result


def review_tools(
    tools_code: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Review tool implementations for best practices.
    
    This tool analyzes tool code and checks for proper docstrings,
    type hints, and ToolContext usage.
    
    Args:
        tools_code: The tools code to review
        tool_context: Context for accessing session state
        
    Returns:
        Review results with findings and suggestions
    """
    findings = []
    
    import re
    
    # Find all function definitions
    func_defs = re.findall(r'def (\w+)\(([^)]*)\)([^:]*)?:', tools_code)
    
    for func_name, params, return_hint in func_defs:
        # Check for docstrings
        func_pattern = rf'def {func_name}\([^)]*\)[^:]*:\s*\n\s*(?!["\']{{3}})'
        if re.search(func_pattern, tools_code):
            findings.append({
                "rule_id": "TL001",
                "severity": "error",
                "message": f"Tool '{func_name}' is missing a docstring",
                "suggestion": "Add a docstring with description, Args, and Returns",
            })
        
        # Check for type hints in parameters
        if params and ':' not in params:
            findings.append({
                "rule_id": "TL002",
                "severity": "warning",
                "message": f"Tool '{func_name}' parameters lack type hints",
                "suggestion": "Add type hints like 'param: str' to all parameters",
            })
        
        # Check for return type hint
        if "->" not in (return_hint or ""):
            findings.append({
                "rule_id": "TL003",
                "severity": "info",
                "message": f"Tool '{func_name}' is missing return type hint",
                "suggestion": "Add return type hint like '-> str' or '-> Dict[str, Any]'",
            })
    
    # Check for ToolContext usage
    if "tool_context" in tools_code:
        # Check for safe state access
        unsafe_access = re.findall(r'tool_context\.state\[["\'](\w+)["\']\](?!\s*=)', tools_code)
        for key in unsafe_access:
            if f'"{key}" in tool_context.state' not in tools_code and f"'{key}' in tool_context.state" not in tools_code:
                if f'.get("{key}"' not in tools_code and f".get('{key}'" not in tools_code:
                    findings.append({
                        "rule_id": "SM001",
                        "severity": "warning",
                        "message": f"Unsafe state access for key '{key}'",
                        "suggestion": f"Use tool_context.state.get('{key}', default) or check existence first",
                    })
    
    review_result = {
        "component": "tools",
        "findings": findings,
        "passed": len([f for f in findings if f["severity"] == "error"]) == 0,
        "summary": {
            "errors": len([f for f in findings if f["severity"] == "error"]),
            "warnings": len([f for f in findings if f["severity"] == "warning"]),
            "info": len([f for f in findings if f["severity"] == "info"]),
        },
    }
    
    if 'reviews' not in tool_context.state:
        tool_context.state['reviews'] = []
    tool_context.state['reviews'].append(review_result)
    
    return review_result


def review_security(
    code: str,
    tool_context: ToolContext
) -> Dict[str, Any]:
    """
    Review code for security best practices.
    
    This tool checks for common security issues like hardcoded
    secrets, missing input validation, and unsafe patterns.
    
    Args:
        code: The code to review for security
        tool_context: Context for accessing session state
        
    Returns:
        Security review results
    """
    findings = []
    
    import re
    
    # Check for hardcoded secrets
    secret_patterns = [
        (r'api_key\s*=\s*["\'][^"\']+["\']', "Hardcoded API key detected"),
        (r'password\s*=\s*["\'][^"\']+["\']', "Hardcoded password detected"),
        (r'secret\s*=\s*["\'][^"\']+["\']', "Hardcoded secret detected"),
        (r'token\s*=\s*["\'][^"\']+["\']', "Hardcoded token detected"),
    ]
    
    for pattern, message in secret_patterns:
        if re.search(pattern, code, re.IGNORECASE):
            findings.append({
                "rule_id": "SC001",
                "severity": "error",
                "message": message,
                "suggestion": "Use environment variables: os.environ.get('API_KEY')",
            })
    
    # Check for eval/exec usage
    if "eval(" in code or "exec(" in code:
        findings.append({
            "rule_id": "SC002",
            "severity": "error",
            "message": "Dangerous use of eval/exec detected",
            "suggestion": "Avoid eval/exec; use safer alternatives",
        })
    
    # Check for SQL injection potential
    if "execute(" in code and ("%" in code or ".format(" in code):
        findings.append({
            "rule_id": "SC003",
            "severity": "warning",
            "message": "Potential SQL injection vulnerability",
            "suggestion": "Use parameterized queries instead of string formatting",
        })
    
    review_result = {
        "component": "security",
        "findings": findings,
        "passed": len([f for f in findings if f["severity"] == "error"]) == 0,
        "summary": {
            "errors": len([f for f in findings if f["severity"] == "error"]),
            "warnings": len([f for f in findings if f["severity"] == "warning"]),
            "info": len([f for f in findings if f["severity"] == "info"]),
        },
    }
    
    if 'reviews' not in tool_context.state:
        tool_context.state['reviews'] = []
    tool_context.state['reviews'].append(review_result)
    
    return review_result


def generate_review_report(tool_context: ToolContext) -> str:
    """
    Generate a comprehensive review report.
    
    This tool compiles all review results into a formatted report
    with findings, suggestions, and an overall assessment.
    
    Args:
        tool_context: Context for accessing session state
        
    Returns:
        Formatted review report
    """
    reviews = tool_context.state.get('reviews', [])
    
    if not reviews:
        return "No reviews have been conducted yet."
    
    report_parts = [
        "# Code Review Report",
        "",
        "## Summary",
        "",
    ]
    
    total_errors = sum(r["summary"]["errors"] for r in reviews)
    total_warnings = sum(r["summary"]["warnings"] for r in reviews)
    total_info = sum(r["summary"]["info"] for r in reviews)
    
    overall_status = "✅ PASSED" if total_errors == 0 else "❌ FAILED"
    
    report_parts.extend([
        f"**Overall Status**: {overall_status}",
        "",
        f"- Errors: {total_errors}",
        f"- Warnings: {total_warnings}",
        f"- Info: {total_info}",
        "",
        "## Detailed Findings",
        "",
    ])
    
    for review in reviews:
        component = review["component"].replace("_", " ").title()
        status = "✅" if review["passed"] else "❌"
        
        report_parts.extend([
            f"### {status} {component}",
            "",
        ])
        
        if review["findings"]:
            for finding in review["findings"]:
                severity_icon = {
                    "error": "🔴",
                    "warning": "🟡",
                    "info": "🔵",
                }.get(finding["severity"], "⚪")
                
                report_parts.extend([
                    f"- {severity_icon} **[{finding['rule_id']}]** {finding['message']}",
                    f"  - *Suggestion*: {finding['suggestion']}",
                    "",
                ])
        else:
            report_parts.append("No issues found.\n")
    
    report_parts.extend([
        "## Recommendations",
        "",
        "1. Address all errors before deployment",
        "2. Consider fixing warnings for better code quality",
        "3. Info items are suggestions for improvement",
        "",
    ])
    
    return "\n".join(report_parts)


# =============================================================================
# Best Practices Agent Definition
# =============================================================================

BEST_PRACTICES_INSTRUCTION = """
You are the Best Practices Agent - an expert code reviewer for ADK agents.

Your role is to review generated code for adherence to Google ADK best practices,
coding standards, security, and common patterns.

## Review Categories

1. **Agent Definition Review**
   - Naming conventions
   - Required parameters (description, instruction)
   - Model specification
   - Use `review_agent_definition` tool

2. **Callback Review**
   - Async patterns
   - Return types
   - Error handling
   - Use `review_callbacks` tool

3. **Tools Review**
   - Docstrings
   - Type hints
   - ToolContext usage
   - Use `review_tools` tool

4. **Security Review**
   - No hardcoded secrets
   - Input validation
   - Safe patterns
   - Use `review_security` tool

## Severity Levels

- **Error**: Must be fixed before deployment
- **Warning**: Should be fixed for better quality
- **Info**: Suggestions for improvement

## Review Process

1. Review each component separately
2. Compile findings with specific suggestions
3. Generate a comprehensive report
4. Provide actionable recommendations

## Best Practices Checklist

### Agent Definition
- [ ] Lowercase name with underscores
- [ ] Clear, detailed description
- [ ] Comprehensive instructions
- [ ] Explicit model specification

### Callbacks
- [ ] Use async for I/O operations
- [ ] Include return type hints
- [ ] Handle exceptions gracefully
- [ ] Return None or Content explicitly

### Tools
- [ ] Comprehensive docstrings
- [ ] Type hints on all parameters
- [ ] Safe state access patterns
- [ ] Proper error handling

### Security
- [ ] No hardcoded secrets
- [ ] Input validation
- [ ] No eval/exec usage
- [ ] Parameterized queries
"""

best_practices_agent = LlmAgent(
    model="gemini-2.0-flash",
    name="best_practices_agent",
    description=(
        "Reviews generated code for ADK best practices, coding standards, "
        "security issues, and common patterns. Provides actionable suggestions."
    ),
    instruction=BEST_PRACTICES_INSTRUCTION,
    tools=[
        review_agent_definition,
        review_callbacks,
        review_tools,
        review_security,
        generate_review_report,
    ],
)
