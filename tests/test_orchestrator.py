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
Tests for the ADK Agent Builder Orchestrator

These tests verify the functionality of the orchestrator agent and its
workflow management capabilities.
"""

import pytest
from unittest.mock import MagicMock, AsyncMock, patch


class TestAnalyzeRequirements:
    """Tests for the analyze_requirements tool."""
    
    def test_basic_requirements_analysis(self):
        """Test basic requirements extraction."""
        from tools.orchestrator_tools import analyze_requirements
        
        # Mock tool context
        tool_context = MagicMock()
        tool_context.state = {}
        
        user_request = "Build a task management agent with memory"
        
        result = analyze_requirements(user_request, tool_context)
        
        assert result['raw_request'] == user_request
        assert result['memory_needed']['session_state'] is True
        assert 'requirements' in tool_context.state
    
    def test_callback_detection(self):
        """Test detection of callback requirements."""
        from tools.orchestrator_tools import analyze_requirements
        
        tool_context = MagicMock()
        tool_context.state = {}
        
        user_request = "Build an agent with logging callbacks"
        
        result = analyze_requirements(user_request, tool_context)
        
        assert result['callbacks_needed']['before_agent'] is True
        assert result['callbacks_needed']['after_agent'] is True
    
    def test_workflow_type_detection(self):
        """Test detection of workflow type."""
        from tools.orchestrator_tools import analyze_requirements
        
        tool_context = MagicMock()
        tool_context.state = {}
        
        # Test sequential workflow
        result = analyze_requirements(
            "Build an agent that processes tasks step by step",
            tool_context
        )
        assert result['workflow_type'] == 'sequential'
        
        # Reset state
        tool_context.state = {}
        
        # Test parallel workflow
        result = analyze_requirements(
            "Build an agent that runs tasks in parallel",
            tool_context
        )
        assert result['workflow_type'] == 'parallel'


class TestWorkflowStatus:
    """Tests for the get_workflow_status tool."""
    
    def test_initial_status(self):
        """Test status when workflow hasn't started."""
        from tools.orchestrator_tools import get_workflow_status
        
        tool_context = MagicMock()
        tool_context.state = {}
        
        status = get_workflow_status(tool_context)
        
        assert status['current_phase'] == 'not_started'
        assert status['design_approved'] is False
    
    def test_status_after_requirements(self):
        """Test status after requirements analysis."""
        from tools.orchestrator_tools import get_workflow_status
        
        tool_context = MagicMock()
        tool_context.state = {
            'workflow_state': {
                'phase': 'requirements_analyzed',
                'design_approved': False,
            }
        }
        
        status = get_workflow_status(tool_context)
        
        assert status['current_phase'] == 'requirements_analyzed'
        assert 'Generate design artifacts' in status['next_actions']


class TestUserApproval:
    """Tests for the user approval workflow."""
    
    def test_request_approval(self):
        """Test approval request generation."""
        from tools.orchestrator_tools import request_user_approval
        
        tool_context = MagicMock()
        tool_context.state = {'workflow_state': {}}
        
        result = request_user_approval(
            "Design summary here",
            "design",
            tool_context
        )
        
        assert result['status'] == 'pending_approval'
        assert result['approval_type'] == 'design'
        assert 'APPROVE' in result['message']
    
    def test_record_approval(self):
        """Test recording approval response."""
        from tools.orchestrator_tools import record_approval_response
        
        tool_context = MagicMock()
        tool_context.state = {'workflow_state': {'phase': 'awaiting_approval'}}
        
        # Test approval
        result = record_approval_response("approve", tool_context)
        assert result['status'] == 'approved'
        assert tool_context.state['workflow_state']['design_approved'] is True
        
        # Reset and test rejection
        tool_context.state = {'workflow_state': {'phase': 'awaiting_approval'}}
        result = record_approval_response("reject", tool_context)
        assert result['status'] == 'rejected'
        
        # Reset and test modification
        tool_context.state = {'workflow_state': {'phase': 'awaiting_approval'}}
        result = record_approval_response("Please add more logging", tool_context)
        assert result['status'] == 'modification_requested'


class TestCompileFinalOutput:
    """Tests for the final output compilation."""
    
    def test_compile_output(self):
        """Test compilation of final output."""
        from tools.orchestrator_tools import compile_final_output
        
        tool_context = MagicMock()
        tool_context.state = {
            'requirements': {'agent_name': 'test_agent'},
            'design_artifacts': {'pseudocode': 'test'},
            'generated_code': {'agent.py': 'code'},
            'reviews': [{'passed': True}],
            'workflow_state': {},
        }
        
        result = compile_final_output(tool_context)
        
        assert result['status'] == 'complete'
        assert 'test_agent' in result['files_to_create'][0]['path']


class TestDesignAgent:
    """Tests for the design agent tools."""
    
    def test_generate_pseudocode(self):
        """Test pseudocode generation."""
        from agents.design_agent import generate_pseudocode
        
        tool_context = MagicMock()
        tool_context.state = {}
        
        result = generate_pseudocode(
            agent_name="test_agent",
            agent_purpose="Test purpose",
            tools_needed=["tool1", "tool2"],
            has_callbacks=True,
            has_memory=True,
            tool_context=tool_context
        )
        
        assert "test_agent" in result
        assert "CALLBACKS:" in result
        assert "STATE MANAGEMENT:" in result
        assert 'design_artifacts' in tool_context.state
    
    def test_generate_flowchart(self):
        """Test flowchart generation."""
        from agents.design_agent import generate_flowchart
        
        tool_context = MagicMock()
        tool_context.state = {}
        
        result = generate_flowchart(
            agent_name="test_agent",
            workflow_steps=["step1", "step2"],
            decision_points=["decision1"],
            has_callbacks=True,
            has_memory=False,
            tool_context=tool_context
        )
        
        assert "```mermaid" in result
        assert "flowchart TD" in result
        assert "test_agent" in result


class TestCallbacksAgent:
    """Tests for the callbacks agent tools."""
    
    def test_generate_before_agent_callback(self):
        """Test before_agent_callback generation."""
        from agents.callbacks_agent import generate_before_agent_callback
        
        tool_context = MagicMock()
        tool_context.state = {}
        
        result = generate_before_agent_callback(
            purpose="Initialize session",
            should_validate_input=True,
            should_initialize_state=True,
            should_log=True,
            custom_logic="",
            tool_context=tool_context
        )
        
        assert "async def before_agent_callback" in result
        assert "callback_context" in result
        assert "return None" in result


class TestMemoryAgent:
    """Tests for the memory agent tools."""
    
    def test_generate_session_service_setup(self):
        """Test session service setup generation."""
        from agents.memory_agent import generate_session_service_setup
        
        tool_context = MagicMock()
        tool_context.state = {}
        
        result = generate_session_service_setup(
            service_type="in_memory",
            persistence_enabled=False,
            custom_config={},
            tool_context=tool_context
        )
        
        assert "InMemorySessionService" in result
        assert "session_service" in result


class TestBestPracticesAgent:
    """Tests for the best practices agent tools."""
    
    def test_review_agent_definition(self):
        """Test agent definition review."""
        from agents.best_practices_agent import review_agent_definition
        
        tool_context = MagicMock()
        tool_context.state = {}
        
        # Test with missing description
        code = '''
        root_agent = LlmAgent(
            model="gemini-2.0-flash",
            name="test_agent",
        )
        '''
        
        result = review_agent_definition(code, tool_context)
        
        assert result['component'] == 'agent_definition'
        assert any(f['rule_id'] == 'AD002' for f in result['findings'])


class TestEvaluationAgent:
    """Tests for the evaluation agent tools."""
    
    def test_generate_test_case(self):
        """Test test case generation."""
        from agents.evaluation_agent import generate_test_case
        
        tool_context = MagicMock()
        tool_context.state = {}
        
        result = generate_test_case(
            test_name="test_basic",
            test_description="Basic test",
            user_input="Hello",
            expected_tool_calls=["greet"],
            expected_response_contains=["hello"],
            tool_context=tool_context
        )
        
        assert result['name'] == 'test_basic'
        assert result['input']['messages'][0]['content'] == 'Hello'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
