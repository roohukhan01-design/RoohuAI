"""Tests for memory store."""

import os
import tempfile

from memory.store import (
    add_message,
    get_profile,
    get_recent_history,
    load_history,
    load_profile,
    save_history,
    save_profile,
    set_profile,
)


class TestMemoryStore:
    """Test cases for memory store functions."""

    def setup_method(self):
        """Set up temporary files for testing."""
        self.temp_dir = tempfile.mkdtemp()
        self.profile_path = os.path.join(self.temp_dir, "user_profile.json")
        self.history_path = os.path.join(self.temp_dir, "history.json")

        # Patch the paths
        import memory.store
        memory.store.PROFILE_PATH = self.profile_path
        memory.store.HISTORY_PATH = self.history_path

    def teardown_method(self):
        """Clean up temp files."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_load_empty_profile(self):
        """Test loading profile when file doesn't exist."""
        profile = load_profile()
        assert profile == {}

    def test_save_and_load_profile(self):
        """Test saving and loading profile."""
        profile = {"name": "Alice", "age": 30}
        save_profile(profile)
        loaded = load_profile()
        assert loaded == profile

    def test_get_profile(self):
        """Test getting a single profile field."""
        save_profile({"name": "Bob", "city": "NYC"})
        assert get_profile("name") == "Bob"
        assert get_profile("city") == "NYC"
        assert get_profile("missing") is None

    def test_set_profile(self):
        """Test setting a single profile field."""
        set_profile("name", "Charlie")
        assert get_profile("name") == "Charlie"

    def test_load_empty_history(self):
        """Test loading history when file doesn't exist."""
        history = load_history()
        assert history == []

    def test_save_and_load_history(self):
        """Test saving and loading history."""
        history = [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi there!"},
        ]
        save_history(history)
        loaded = load_history()
        assert loaded == history

    def test_add_message(self):
        """Test adding a message to history."""
        add_message("user", "Test message")
        history = load_history()
        assert len(history) == 1
        assert history[0]["role"] == "user"
        assert history[0]["content"] == "Test message"

    def test_get_recent_history(self):
        """Test getting recent history with limit."""
        for i in range(15):
            add_message("user", f"Message {i}")
        recent = get_recent_history(5)
        assert len(recent) == 5
        assert recent[0]["content"] == "Message 10"
        assert recent[-1]["content"] == "Message 14"
