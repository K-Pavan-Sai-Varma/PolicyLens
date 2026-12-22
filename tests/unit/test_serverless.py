import unittest
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.api.main import Settings, Problem
from app.api.serverless import Instance, build


class ColdStart(unittest.TestCase):
    def test_worker_shares_one_index_and_serves_pdfs_before_loading(self):
        worker = Instance()
        app = build(Settings(_env_file=None, policylens_live=False), instance=worker)
        with (
            TemporaryDirectory() as folder,
            patch("app.api.serverless.mkdtemp", return_value=folder),
            patch("app.api.serverless.Runtime") as runtime,
        ):
            with TestClient(app) as client:
                self.assertEqual(client.get("/health").status_code, 200)
                self.assertEqual(
                    client.get("/ready").json()["code"], "generation_disabled"
                )
                for tail in ("#page=2", "/download"):
                    result = client.get("/api/policies/AGT-01" + tail)
                    self.assertTrue(result.content.startswith(b"%PDF"))
                runtime.assert_not_called()
                with ThreadPoolExecutor(max_workers=4) as pool:
                    results = list(pool.map(lambda _: worker.load(), range(4)))
                self.assertTrue(all(r is runtime.return_value for r in results))
                runtime.assert_called_once()

    def test_failed_instance_does_not_repeat_partial_initialization(self):
        worker = Instance()
        with (
            TemporaryDirectory() as folder,
            patch("app.api.serverless.mkdtemp", return_value=folder),
            patch("app.api.serverless.Runtime", side_effect=OSError) as runtime,
        ):
            for _ in range(2):
                self.assertRaises(Problem, worker.load)
            runtime.assert_called_once()
            with TestClient(
                build(Settings(_env_file=None, policylens_live=False), instance=worker)
            ) as client:
                self.assertEqual(client.get("/ready").json()["code"], "runtime_failed")
