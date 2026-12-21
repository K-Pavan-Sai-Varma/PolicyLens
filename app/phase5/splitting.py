"""Contiguous, page-local variants. All offsets refer to the same rendered source body."""
import json
import re
from app.baseline.dense import units, split_page, fingerprint, POLICIES, APPROVED
from app.phase5.scoring import require, page_text, OUTPUT
from scripts.prepare_phase5 import digest


def spans(page):
    start = 0
    for ref, text, atomic in units(page):
        end = start + len(text)
        yield start, end, ref, atomic
        start = end + 1


def cuts(page, body, method):
    """Eligible cut offsets. Table rows are indivisible under every policy."""
    words, blocks, sentences, groups = [], [], [], []
    for a, b, ref, atomic in spans(page):
        blocks.append(b)
        if not atomic:
            words.extend(a+m.start() for m in re.finditer(r"\s+", body[a:b]))
            sentences.extend(a+m.end() for m in re.finditer(r"[.!?](?=\s+[A-Z])", body[a:b]))
        words.append(b)
        sentences.append(b)
        if ref in ("block0", "block2.row2", "block6", "block7"):
            groups.append(b)
    return words, blocks, sentences, groups


def windows(page, enc, cap, overlap, method):
    body = page_text(page)
    prefix = page["section_heading"] + "\n"
    require(cap <= enc.limit and overlap in (0, 10, 20), "Unsupported budget")
    if method == "fixed" and not overlap:
        cursor = 0
        for text, _ in split_page(page, enc, cap):
            part = text[len(prefix):]
            a = body.index(part, cursor)
            cursor = a + len(part)
            yield a, cursor
        return
    words, blocks, sentences, groups = cuts(page, body, method)
    scores = {}
    if method == "semantic":
        vectors = enc.encode([body[a:b].strip() for a,b in zip([0]+sentences, sentences)])
        scores = {p: float(vectors[i] @ vectors[i+1]) for i,p in enumerate(sentences[:-1])}
    a = 0
    previous = 0
    while a < len(body):
        # Monotone token offsets avoid repeated full-page encoding.
        offsets = enc.tokenizer(prefix + body[a:], add_special_tokens=False, truncation=False,
                                return_offsets_mapping=True, verbose=False)["offset_mapping"]
        limit = cap - enc.tokenizer.num_special_tokens_to_add(pair=False)
        high = a + offsets[min(len(offsets), limit)-1][1] - len(prefix)
        eligible = [p for p in words if previous < p <= high]
        if not eligible and a < previous:
            a = previous+1
            continue
        require(eligible, "Indivisible row or word exceeds budget")
        b = eligible[-1]
        if b < len(body):
            def choose(boundaries, floor):
                return [p for p in boundaries if max(previous, a+floor*(b-a)) < p <= b]
            if method == "recursive":
                # Paragraph, then sentence, then word if the higher-level block is too large.
                b = (choose(blocks,.5) or choose(sentences,.5) or eligible)[-1]
            elif method == "sentence":
                b = (choose(sentences,0) or eligible)[-1]
            elif method == "semantic":
                valid = choose(sentences,.55)
                b = min(valid, key=lambda p: scores[p]) if valid else (choose(sentences,0) or eligible)[-1]
            elif method == "section":
                b = (choose(groups,0) or choose(blocks,0) or eligible)[-1]
            elif method != "fixed":
                raise ValueError(method)
        require(enc.count(prefix + body[a:b]) <= cap, "Split exceeds token cap")
        yield a, b
        if b == len(body):
            break
        previous = b
        new_start = b+1
        if overlap:
            # Take at most the target suffix, walking back over complete words/rows only.
            for p in reversed([w+1 for w in words if a < w+1 < b]):
                if enc.count(body[p:b])-enc.tokenizer.num_special_tokens_to_add(pair=False) > cap*overlap//100:
                    break
                new_start = p
        a = new_start


def build(source, enc, method, cap, overlap):
    items = {}
    for doc in json.loads(OUTPUT.read_bytes())["documents"]:
        base = {k:v for k,v in doc.items() if k != "pages"}
        file = POLICIES / doc["filename"]
        require(doc["document_id"] in APPROVED and file.resolve()==file
                and file.name == doc["document_id"]+".pdf" and digest(file)==doc["source_sha256"],
                "Unverified policy")
        for page in doc["pages"]:
            key = doc["document_id"], page["physical_page"]
            require(source[key] == page, "Source changed")
            body = page_text(page)
            prefix = page["section_heading"] + "\n"
            last = 0
            for n,(a,b) in enumerate(windows(page, enc, cap, overlap, method)):
                require(not body[last:a].strip() and b > last, "Missing text or duplicate chunk")
                refs = []
                for left,right,ref,atomic in spans(page):
                    if left < b and right > a:
                        require(not atomic or (a<=left and b>=right), "Partial table row")
                        refs.append(ref)
                text = prefix + body[a:b]
                count = enc.count(text)
                require(count <= cap, "Truncation risk")
                meta = dict(base, page=page["physical_page"], section_id=page["section_id"],
                            heading=page["section_heading"], ordinal=n, source_blocks=json.dumps(refs),
                            tokens=count, start=a, end=b, overlap_chars=max(0,last-a))
                items[fingerprint([meta,text])] = dict(text=text, metadata=meta)
                last = b
            require(last == len(body), "Incomplete page")
    return items
