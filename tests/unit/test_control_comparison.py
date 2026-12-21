import unittest
from copy import deepcopy
from scripts.score_phase8 import compare, read, HISTORY, verify_response
from scripts.control_phase8 import contexts, manifest


class Comparison(unittest.TestCase):
    def test_paired(self):
        row,hits = next(contexts())
        old = {row["id"]:read(HISTORY)["responses"][row["id"]]}
        candidate = deepcopy(old)
        candidate[row["id"]]["relevant"] = True
        result = compare([row],candidate,old)
        self.assertEqual(result["after"]["relevancy"]["value"],1)
        self.assertEqual(result["before"]["answer_correctness"],result["after"]["answer_correctness"])
        candidate[row["id"]]["claims"][0]["supporting_ranks"] = [5]
        with self.assertRaises(ValueError):
            compare([row],candidate,old)

    def test_verify(self):
        plan = manifest()
        row,hits = next(contexts())
        key = row["id"]
        response = dict(provider=plan["provider"],model=plan["model"],prompt_sha256=plan["prompt"],
                        content_hash=plan["records"][key]["content_hash"],cached=False,
                        request_attempted=True,citations=[],quota={"x-ratelimit-limit-requests":"100",
                        "x-ratelimit-limit-tokens":"8000"})
        self.assertEqual(verify_response(response,plan,key,hits),[])
        response["citations"] = [{"chunk_id":"untrusted"}]
        with self.assertRaises(ValueError):
            verify_response(response,plan,key,hits)
