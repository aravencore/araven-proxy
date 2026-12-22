from araven_proxy.store import FlowStore


def test_ring_buffer_keeps_newest_first() -> None:
    store = FlowStore(limit=2)
    store.add({"id": "one"})
    store.add({"id": "two"})
    store.add({"id": "three"})
    assert [flow["id"] for flow in store.all()] == ["three", "two"]


def test_clear() -> None:
    store = FlowStore()
    store.add({"id": "one"})
    store.clear()
    assert len(store) == 0
