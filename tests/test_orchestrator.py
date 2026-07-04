"""Tests for orchestrator."""

from unittest.mock import MagicMock, patch

from agents.orchestrator import _generate_summary, execute


class TestOrchestrator:
    """Test cases for orchestrator functions."""

    def test_generate_summary(self):
        """Test summary generation."""
        plan = {
            "goal": "Test goal",
            "steps": ["Step 1", "Step 2"],
            "agents": ["Research Agent", "Coding Agent"],
        }
        outputs = [
            ("Research Agent", "Research output"),
            ("Coding Agent", "Coding output"),
        ]
        summary = _generate_summary(plan, outputs)
        assert "Test goal" in summary
        assert "Research Agent, Coding Agent" in summary
        assert "Step 1" in summary
        assert "Step 2" in summary
        assert "Total agents: 2" in summary
        assert "Successful outputs: 2" in summary

    def test_generate_summary_with_error(self):
        """Test summary with error output."""
        plan = {"goal": "Test", "steps": ["Step 1"], "agents": ["Research Agent"]}
        outputs = [("Research Agent", "Error: Something failed")]
        summary = _generate_summary(plan, outputs)
        assert "Successful outputs: 0" in summary

    @patch("agents.orchestrator.AGENT_MAP")
    def test_execute_single_agent(self, mock_agent_map):
        """Test executing a single agent."""
        mock_func = MagicMock(return_value="Agent output")
        mock_agent_map.get.return_value = mock_func

        plan = {
            "goal": "Test goal",
            "steps": ["Step 1"],
            "agents": ["Coding Agent"],
        }
        result = execute(plan, "test input")

        assert "Coding Agent" in result
        assert "Agent output" in result
        assert "SUMMARY" in result
        mock_func.assert_called_once_with("test input")

    @patch("agents.orchestrator.AGENT_MAP")
    def test_execute_multiple_agents(self, mock_agent_map):
        """Test executing multiple agents in sequence."""
        mock_research = MagicMock(return_value="Research output")
        mock_coding = MagicMock(return_value="Coding output")
        mock_agent_map.get.side_effect = lambda name: {
            "Research Agent": mock_research,
            "Coding Agent": mock_coding,
        }.get(name)

        plan = {
            "goal": "Build a website",
            "steps": ["Research", "Code"],
            "agents": ["Research Agent", "Coding Agent"],
        }
        result = execute(plan, "create a website")

        assert "Research Agent" in result
        assert "Research output" in result
        assert "Coding Agent" in result
        assert "Coding output" in result
        assert "SUMMARY" in result

        # Check that second agent received context from first
        calls = mock_coding.call_args_list
        assert len(calls) == 1
        context = calls[0][0][0]
        assert "Previous agent outputs" in context
        assert "Research output" in context

    @patch("agents.orchestrator.AGENT_MAP")
    def test_execute_unknown_agent(self, mock_agent_map):
        """Test handling of unknown agent."""
        mock_agent_map.get.return_value = None

        plan = {
            "goal": "Test",
            "steps": ["Step 1"],
            "agents": ["Unknown Agent"],
        }
        result = execute(plan, "test")
        assert "Unknown agent: Unknown Agent" in result
