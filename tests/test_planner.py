"""Tests for planner agent."""


from agents.planner import _fallback_plan


class TestPlanner:
    """Test cases for planner functions."""

    def test_fallback_website(self):
        """Test fallback plan for website creation."""
        result = _fallback_plan("create a weather website")
        assert "website" in result["goal"].lower()
        assert len(result["steps"]) >= 2
        assert "Research Agent" in result["agents"]
        assert "Coding Agent" in result["agents"]

    def test_fallback_explanation(self):
        """Test fallback plan for explanations."""
        result = _fallback_plan("explain quantum physics")
        assert "explain" in result["goal"].lower()
        assert "Research Agent" in result["agents"]
        assert "Coding Agent" not in result["agents"]

    def test_fallback_image(self):
        """Test fallback plan for image generation."""
        result = _fallback_plan("make a youtube thumbnail")
        assert "visual" in result["goal"].lower() or "design" in result["goal"].lower()
        assert "Image Agent" in result["agents"]

    def test_fallback_video(self):
        """Test fallback plan for video creation."""
        result = _fallback_plan("create a youtube video script")
        assert "video" in result["goal"].lower()
        assert "Video Agent" in result["agents"]
        assert "Image Agent" in result["agents"]

    def test_fallback_social(self):
        """Test fallback plan for social media."""
        result = _fallback_plan("write a tweet about AI")
        assert "social" in result["goal"].lower()
        assert "Social Agent" in result["agents"]

    def test_fallback_default(self):
        """Test default fallback plan."""
        result = _fallback_plan("some random request")
        assert result["goal"] == "some random request"
        assert "Coding Agent" in result["agents"]

    def test_plan_structure(self):
        """Test that plan returns correct structure."""
        result = _fallback_plan("test")
        assert "goal" in result
        assert "steps" in result
        assert "agents" in result
        assert isinstance(result["goal"], str)
        assert isinstance(result["steps"], list)
        assert isinstance(result["agents"], list)
        assert len(result["steps"]) > 0
        assert len(result["agents"]) > 0
