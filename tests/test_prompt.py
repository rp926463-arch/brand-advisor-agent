"""Tests for dynamic system prompt generation."""

from brand_advisor_agent.src.core.prompt import get_system_prompt


def test_prompt_includes_platform_names() -> None:
    prompt = get_system_prompt(["medium", "linkedin"])
    assert "Medium" in prompt
    assert "Linkedin" in prompt


def test_prompt_includes_medium_tools() -> None:
    prompt = get_system_prompt(["medium"])
    assert "get_user_profile" in prompt
    assert "get_all_articles" in prompt


def test_prompt_includes_linkedin_tools() -> None:
    prompt = get_system_prompt(["linkedin"])
    assert "get_linkedin_profile" in prompt
    assert "share_linkedin_post" in prompt


def test_prompt_unknown_platform_uses_fallback() -> None:
    prompt = get_system_prompt(["youtube"])
    assert "YouTube" in prompt
    assert "get_channel_stats" in prompt


def test_prompt_includes_roshan_profile() -> None:
    prompt = get_system_prompt(["medium"])
    assert "Roshan Patil" in prompt
    assert "Senior Data Engineer" in prompt
    assert "Red Hat" in prompt


def test_prompt_includes_content_pillars() -> None:
    prompt = get_system_prompt()
    assert "Data Engineering Deep Dives" in prompt
    assert "RAG & AI Engineering" in prompt


def test_prompt_includes_medium_username_instruction() -> None:
    prompt = get_system_prompt(["medium"])
    assert "roshan.patil6463" in prompt


def test_prompt_defaults_to_medium_and_linkedin() -> None:
    prompt = get_system_prompt()
    assert "Medium" in prompt
    assert "Linkedin" in prompt
