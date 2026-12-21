"""Optional CPU-only second stage over an existing ordered chunk prefix."""
from math import isfinite
from scripts.prepare_phase7 import PATH, SHA, digest


def rerank(question, candidates, items, scorer=None):
    keys = [key for key,_ in candidates]
    if not keys or len(set(keys)) != len(keys) or not question.strip():
        raise ValueError("Invalid request or candidate list")
    if scorer is None:
        return list(candidates), []
    scores, lengths = scorer([(question, items[key]["text"]) for key in keys])
    if len(lengths) != len(keys) or len(scores) != len(keys) or not all(map(isfinite,scores)):
        raise ValueError("Invalid model output")
    return sorted(zip(keys,scores),key=lambda x:(-x[1],x[0])), lengths


class Pairs:
    """One local model per sequential worker, with no downloads at inference."""
    def __init__(self):
        import torch
        from sentence_transformers import CrossEncoder
        if any(digest(PATH/file) != expected for file,expected in SHA.items()):
            raise ValueError("Check cached cross-encoder files")
        torch.set_num_threads(2)
        self.ce = CrossEncoder(str(PATH),device="cpu",local_files_only=True,
                               trust_remote_code=False,activation_fn=torch.nn.Identity())
        config = self.ce.model.config
        self.limit = min(config.max_position_embeddings,self.ce.tokenizer.model_max_length)
        if (config.num_hidden_layers, config.num_labels, self.limit) != (6,1,512):
            raise ValueError("Unexpected cross-encoder profile")

    def __call__(self,pairs):
        expected = self.ce.tokenizer(pairs,truncation=False,padding=False,
                                     verbose=False)["input_ids"]
        lengths = [len(ids) for ids in expected]
        if max(lengths)>self.limit:
            raise ValueError("Pair exceeds model limit")
        observed = []

        def check(module,args,kwargs):
            for ids,mask in zip(kwargs["input_ids"],kwargs["attention_mask"],strict=True):
                actual = ids[mask.bool()].tolist()
                if actual != expected[len(observed)]:
                    raise ValueError("Pair changed before inference")
                observed.append(len(actual))

        hook = self.ce.model.register_forward_pre_hook(check,with_kwargs=True)
        try:
            values = self.ce.predict(pairs,batch_size=8,show_progress_bar=False)
        finally:
            hook.remove()
        if lengths != observed:
            raise ValueError("Incomplete pair audit")
        return values.reshape(-1).tolist(), lengths
