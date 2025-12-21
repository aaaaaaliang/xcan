class EventBus:
    def __init__(self):
        self._subscribers = []

    def subscribe(self, handler):
        self._subscribers.append(handler)

    def publish(self, event):
        for handler in self._subscribers:
            handler(event)
