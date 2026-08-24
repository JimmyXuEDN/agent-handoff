"""Tests for profile loading and configuration."""

from agent_handoff.config import get_profile, TARGET_NAMES
from agent_handoff.profiles import Profile


def test_all_targets_load():
    """All target profiles should load without error."""
    for name in TARGET_NAMES:
        profile = get_profile(name)
        assert isinstance(profile, Profile)
        assert profile.name == name


def test_profile_preserves_code_references():
    """Claude and DeepSeek should preserve code references."""
    claude = get_profile("claude")
    deepseek = get_profile("deepseek")
    assert claude.preserve_code_references is True
    assert deepseek.preserve_code_references is True


def test_profile_no_code_references():
    """Generic, ChatGPT, Mimo should not preserve code references."""
    for name in ["generic", "chatgpt", "mimo"]:
        profile = get_profile(name)
        assert profile.preserve_code_references is False


def test_invalid_target_raises():
    """Unknown target should raise ValueError."""
    try:
        get_profile("invalid")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "Unknown target" in str(e)


def test_profile_emphasis():
    """Each profile should have emphasis list."""
    for name in TARGET_NAMES:
        profile = get_profile(name)
        assert isinstance(profile.emphasis, list)
        assert len(profile.emphasis) > 0
