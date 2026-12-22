import unittest
from app.api.state import RateLimit, Sessions


class MemoryLimits(unittest.TestCase):
    def test_expiry_eviction_and_single_use(self):
        now = [1]
        store = Sessions(ttl=60, capacity=2, clock=lambda: now[0])
        first, second, third = [store.put(n) for n in range(3)]
        self.assertIsNone(store.take(first))
        self.assertEqual(store.take(second), 1)
        self.assertIsNone(store.take(second))
        now[0] += 60
        self.assertIsNone(store.take(third))

    def test_sliding_window_and_client_isolation(self):
        now = [0]
        limit = RateLimit(1, clock=lambda: now[0])
        self.assertTrue(limit.allow("one"))
        self.assertFalse(limit.allow("one"))
        self.assertTrue(limit.allow("two"))
        now[0] = 60
        self.assertTrue(limit.allow("one"))
