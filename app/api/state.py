"""Bounded, single-worker state. No persistent chat history or identity claims."""
from math import ceil
from collections import deque
from dataclasses import dataclass
from secrets import token_urlsafe
from threading import Lock
from time import monotonic


@dataclass
class Pending:
    question: str
    field: str | None
    selections: dict[str, str]


class Sessions:
    def __init__(self, ttl=600, capacity=256, clock=monotonic):
        self.ttl, self.capacity, self.clock = ttl, capacity, clock
        self.entries = {}
        self.lock = Lock()

    def put(self, pending, key=None):
        with self.lock:
            now = self.clock()
            while self.entries:
                oldest = next(iter(self.entries))
                if self.entries[oldest][0] > now and len(self.entries) < self.capacity:
                    break
                del self.entries[oldest]
            key = key or token_urlsafe(32)
            self.entries[key] = now + self.ttl, pending
            return key

    def take(self, key):
        with self.lock:
            expiry, pending = self.entries.pop(key, (0, None))
            return pending if expiry > self.clock() else None


class RateLimit:
    def __init__(self, limit, clock=monotonic):
        self.limit, self.clock = limit, clock
        self.buckets = {}
        self.lock = Lock()

    def allow(self, client):
        return not self.wait(client)

    def wait(self, client):
        with self.lock:
            now = self.clock()
            if len(self.buckets) >= 1024:
                self.buckets = {k:q for k,q in self.buckets.items() if q[-1] > now-60}
                if client not in self.buckets and len(self.buckets) >= 1024:
                    return ceil(min(q[-1] for q in self.buckets.values())+60-now)
            stamps = self.buckets.setdefault(client, deque())
            while stamps and stamps[0] <= now-60:
                stamps.popleft()
            if len(stamps) >= self.limit:
                return ceil(stamps[0]+60-now)
            stamps.append(now)
            return 0
