"""
Lightweight in-memory store for tracking online users.
Used by both the WebSocket consumer and the REST API.
"""
_online: set[str] = set()


def add(username: str):
    _online.add(username)


def remove(username: str):
    _online.discard(username)


def get_users() -> list[str]:
    return sorted(_online)


def is_online(username: str) -> bool:
    return username in _online