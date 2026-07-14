"""Tests for ThreadRegistry."""

from brand_advisor_agent.src.core.storage import ThreadRegistry


def test_register_and_list() -> None:
    registry = ThreadRegistry()
    registry.register("t-1", "alice", "First chat")
    threads = registry.list_threads("alice")
    assert len(threads) == 1
    assert threads[0].thread_id == "t-1"
    assert threads[0].title == "First chat"
    assert threads[0].user_id == "alice"


def test_register_duplicate_is_noop() -> None:
    registry = ThreadRegistry()
    registry.register("t-1", "alice", "First")
    registry.register("t-1", "alice", "Second")
    threads = registry.list_threads("alice")
    assert len(threads) == 1
    assert threads[0].title == "First"


def test_default_title() -> None:
    registry = ThreadRegistry()
    registry.register("t-1", "alice")
    assert registry.list_threads("alice")[0].title == "New conversation"


def test_update_title() -> None:
    registry = ThreadRegistry()
    registry.register("t-1", "alice", "Old title")
    registry.update_title("t-1", "New title")
    assert registry.list_threads("alice")[0].title == "New title"


def test_update_title_truncates_at_60() -> None:
    registry = ThreadRegistry()
    registry.register("t-1", "alice", "Short")
    registry.update_title("t-1", "x" * 100)
    assert len(registry.list_threads("alice")[0].title) == 60


def test_update_title_unknown_thread_is_noop() -> None:
    registry = ThreadRegistry()
    registry.update_title("nonexistent", "title")


def test_list_threads_unknown_user() -> None:
    registry = ThreadRegistry()
    assert registry.list_threads("nobody") == []


def test_multiple_threads_ordered_newest_first() -> None:
    registry = ThreadRegistry()
    registry.register("t-1", "alice", "First")
    registry.register("t-2", "alice", "Second")
    registry.register("t-3", "alice", "Third")
    threads = registry.list_threads("alice")
    assert [t.thread_id for t in threads] == ["t-3", "t-2", "t-1"]


def test_threads_isolated_by_user() -> None:
    registry = ThreadRegistry()
    registry.register("t-1", "alice", "Alice thread")
    registry.register("t-2", "bob", "Bob thread")
    assert len(registry.list_threads("alice")) == 1
    assert len(registry.list_threads("bob")) == 1
    assert registry.list_threads("alice")[0].title == "Alice thread"
