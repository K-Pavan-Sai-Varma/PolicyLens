"""Selected Phase 8 flow. Retrieval and the validated generator are supplied by the caller."""
from app.baseline.generation import Generator, UNAVAILABLE, validate
from app.phase8.boundary import gate
from app.phase8.clarification import route, BANDS, CATEGORIES, STAGES
from app.phase8.sources import Catalog


# Only the reply to the immediately pending question is accepted.
CHOICES = {"band": BANDS, "category": CATEGORIES, "stage": STAGES,
           "period": ("prior", "current"), "absence": ("above", "within")}


def answer(question: str, hits: list, catalog: Catalog, generator: Generator, *, session=None):
    """Use one session-scoped generator and only same-event declarations."""
    stop = gate(question, hits, catalog)
    if stop is not None:
        return stop

    keys = [h["id"] for h in hits]
    original = question
    supplied = {}
    decision = route(catalog, keys, original)
    while decision.field:
        choice = session.get(decision.field) if isinstance(session, dict) else None
        if decision.field in supplied or not isinstance(choice, str) or choice not in CHOICES[decision.field]:
            return dict(status="clarify", answer=decision.question, citations=[], field=decision.field)
        question += f" Follow-up: {decision.question} My selection: {choice}."
        if len(question) > 1000:
            return gate(question, hits, catalog)
        # Resolve nested questions against the original wording rather than
        # treating the alternatives in our own question as user assertions.
        supplied[decision.field] = choice
        decision = route(catalog, keys, original, supplied)

    # The generator constructs citations from the supplied hits. Do not expose
    # diagnostic fields, provider errors or citation objects from an unverified cache.
    result = generator.answer(question, hits)
    if result.get("status") != "unavailable":
        try:
            ids = [h["id"] for h in hits]
            ranks = [ids.index(c["chunk_id"]) + 1 for c in result["citations"]]
            safe = validate(dict(status=result["status"], answer=result["answer"],
                                 citations=ranks), hits)
            if safe["citations"] == result["citations"]:
                return safe
        except (ValueError, TypeError, KeyError):
            pass
    return dict(status="unavailable", answer=UNAVAILABLE, citations=[])
