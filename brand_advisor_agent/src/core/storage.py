from datetime import datetime, timezone

from langgraph.checkpoint.memory import InMemorySaver

from brand_advisor_agent.src.schema import ThreadSummary

memory_saver = InMemorySaver()


class ThreadRegistry:
    def __init__(self) -> None:
        self._threads: dict[str, ThreadSummary] = {}
        self._user_threads: dict[str, list[str]] = {}

    def register(self, thread_id: str, user_id: str, title: str = "") -> None:
        if thread_id in self._threads:
            return
        summary = ThreadSummary(
            thread_id=thread_id,
            title=title or "New conversation",
            created_at=datetime.now(timezone.utc).isoformat(),
            user_id=user_id,
        )
        self._threads[thread_id] = summary
        self._user_threads.setdefault(user_id, []).insert(0, thread_id)

    def update_title(self, thread_id: str, title: str) -> None:
        if thread_id in self._threads:
            self._threads[thread_id].title = title[:60]

    def list_threads(self, user_id: str) -> list[ThreadSummary]:
        ids = self._user_threads.get(user_id, [])
        return [self._threads[tid] for tid in ids if tid in self._threads]


thread_registry = ThreadRegistry()
