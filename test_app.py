import asyncio
import unittest
from app import review, run, worker


class TestReview(unittest.TestCase):
    def test_ready(self):
        self.assertEqual(run("Routine release")["decision"], "ready")

    def test_block(self):
        self.assertEqual(run("Missing approval")["decision"], "hold")

    def test_boundary(self):
        self.assertEqual(asyncio.run(review(1, True, "ok"))["decision"], "hold")

    def test_unknown(self):
        self.assertEqual(run("Unavailable metrics")["decision"], "escalate")

    def test_block_dominates(self):
        self.assertEqual(asyncio.run(review(1, False, "offline"))["decision"], "hold")

    def test_retry_only_failed_worker(self):
        result = run("Transient timeout")
        self.assertEqual([f["attempts"] for f in result["findings"]], [2, 1])
        self.assertEqual(result["decision"], "ready")

    def test_invalid(self):
        self.assertEqual(asyncio.run(review(-1, True, "ok"))["decision"], "escalate")

    def test_timeout(self):
        f = asyncio.run(worker("slow", lambda _: asyncio.sleep(1), timeout=0.005))
        self.assertEqual((f.status, f.attempts), ("unknown", 2))
