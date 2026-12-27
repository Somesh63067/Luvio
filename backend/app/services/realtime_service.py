import json
import queue
import threading
from collections import defaultdict


class RealtimeBroker:
    """Thread-safe in-memory SSE broker for local development mode.

    In Supabase mode, clients subscribe directly to Supabase Realtime channels
    in addition to REST persistence.
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._subscribers: dict[str, list[queue.Queue]] = defaultdict(list)

    def subscribe(self, user_id: str) -> queue.Queue:
        q: queue.Queue = queue.Queue(maxsize=100)
        with self._lock:
            self._subscribers[user_id].append(q)
        return q

    def unsubscribe(self, user_id: str, q: queue.Queue) -> None:
        with self._lock:
            if user_id in self._subscribers:
                try:
                    self._subscribers[user_id].remove(q)
                except ValueError:
                    pass
                if not self._subscribers[user_id]:
                    del self._subscribers[user_id]

    def publish(self, user_id: str, event: str, data: dict) -> None:
        payload = {"event": event, "data": data}
        with self._lock:
            queues = list(self._subscribers.get(user_id, []))
        for q in queues:
            try:
                q.put_nowait(payload)
            except queue.Full:
                pass

    @staticmethod
    def format_sse(event: str, data: dict) -> str:
        return f"event: {event}\ndata: {json.dumps(data)}\n\n"


broker = RealtimeBroker()
