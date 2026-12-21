import unittest
from app.phase7.rerank import rerank, Pairs


class RankTests(unittest.TestCase):
    def test_optional_and_ties(self):
        hits = [("b",.9),("a",.1)]
        self.assertEqual(rerank("policy",hits,{}),(hits,[]))
        items = {k:dict(text=k) for k,_ in hits}
        def score(pairs):
            self.assertEqual(pairs,[("policy","b"),("policy","a")])
            return [1.,1.],[5,5]
        self.assertEqual(rerank("policy",hits,items,score)[0],[("a",1.),("b",1.)])
        for bad in ([],[float("nan"),1]):
            with self.assertRaises(ValueError):
                rerank("policy",hits,items,lambda _: (bad,[5,5]))
        with self.assertRaises(ValueError):
            rerank("policy",hits+hits,items)

    def test_oversize_before_forward(self):
        from unittest.mock import Mock
        scorer = Pairs.__new__(Pairs)
        scorer.ce = Mock()
        scorer.limit = 512
        scorer.ce.tokenizer.return_value = {"input_ids":[[0]*513]}
        with self.assertRaisesRegex(ValueError,"limit"):
            scorer([("q","text")])
        scorer.ce.predict.assert_not_called()
