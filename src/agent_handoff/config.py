"""Configuration and profile loading."""

from agent_handoff.profiles import Profile
from agent_handoff.profiles.chatgpt import CHATGPT
from agent_handoff.profiles.claude import CLAUDE
from agent_handoff.profiles.deepseek import DEEPSEEK
from agent_handoff.profiles.generic import GENERIC
from agent_handoff.profiles.mimo import MIMO

PROFILES: dict[str, Profile] = {
    "generic": GENERIC,
    "claude": CLAUDE,
    "chatgpt": CHATGPT,
    "mimo": MIMO,
    "deepseek": DEEPSEEK,
}

TARGET_NAMES = list(PROFILES.keys())


def get_profile(target: str) -> Profile:
    """Get profile by target name."""
    if target not in PROFILES:
        raise ValueError(f"Unknown target: {target}. Available: {', '.join(TARGET_NAMES)}")
    return PROFILES[target]
