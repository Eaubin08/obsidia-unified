from adapter_p1 import route_message


def test_route_message_memory_topic_read_only():
    r = route_message("Que dit la mémoire sur le routeur Brody ?")
    assert r["ok"] and r["topic"] == "MEMORY_QUERY" and r["authority"] == "NONE" and r["read_only"] is True
    assert r["primary_query"] == "memory"


def test_route_message_refuses_empty():
    assert route_message("   ")["ok"] is False
    assert route_message(None)["ok"] is False
