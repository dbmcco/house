from typing import Callable, Dict, List, Type, Any

class ProtoBus:
    def __init__(self):
        # mapping event type (string or class) to a list of callbacks
        self._subscribers: Dict[Any, List[Callable]] = {}

    def subscribe(self, event_type: Any, callback: Callable):
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)

    def emit(self, event: Any):
        # We'll use the class type as the key for simplicity in this prototype
        event_type = type(event)
        if event_type in self._subscribers:
            for callback in self._subscribers[event_type]:
                callback(event)

# Singleton instance for the prototype
bus = ProtoBus()
