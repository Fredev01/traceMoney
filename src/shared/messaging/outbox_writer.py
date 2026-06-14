from src.shared.domain.domain_event import DomainEvent
from src.shared.infrastructure.event_bus import InMemoryEventBus


class OutboxWriter:
    """Not durable. Buffers integration events in memory and publishes them to the
    in-process bus after the owning transaction commits. Single-process only."""

    def __init__(self, event_bus: InMemoryEventBus) -> None:
        self._bus = event_bus
        self._buffer: list[DomainEvent] = []

    def add(self, event: DomainEvent) -> None:
        self._buffer.append(event)

    def add_all(self, events: list[DomainEvent]) -> None:
        self._buffer.extend(events)

    async def flush(self) -> None:
        if self._buffer:
            await self._bus.publish_all(self._buffer)
            self._buffer.clear()
