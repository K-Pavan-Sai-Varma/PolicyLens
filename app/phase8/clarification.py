"""Research-only pre-generation routing over verified Asteron evidence."""
import re
from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class Decision:
    field: str = ""
    question: str = ""
    source: str = ""


# Reviewed vocabulary for the policy dimensions, independent of evaluation records.
CATEGORIES = {"permanent": "permanent", "contractual": "contractual|contractor|fixed.term",
              "intern": "intern|internship"}
BANDS = {"domestic": "domestic|within (?:my |the )?home.office country",
         "international": "international|overseas|abroad|cross.border"}
STAGES = {"confirmed": "confirmed|after confirmation|past probation",
          "probation": "probation|probationary"}
EXPENSES = {"room": "rooms?|lodging|hotels?|accommodation",
            "meals": "meals?|food|dinner|lunch|breakfast",
            "local transit": "transit|transport(?:ation)?|taxis?|cabs?|bus|metro"}
NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve".split()


def matches(pattern, text):
    return bool(re.search(r"\b(?:" + pattern + r")\b", text))


def values(options, text):
    return {key for key, pattern in options.items() if matches(pattern, text)}


def duration(text, threshold):
    # Only count durations explicitly connected to a sick absence.
    for m in re.finditer(r"\b(\d+|" + "|".join(NUMBERS) +
                         r") (?:consecutive )?(?:(?:scheduled |working )(?:sick )?days?|(?:scheduled )?shifts?)\b", text):
        around = text[max(0, m.start()-24):m.end()+20]
        if matches("sick|ill|unwell|absent|missed|off work|away", around):
            if matches("calendar|nonconsecutive|separate|weeks?", around):
                continue
            n = int(m[1]) if m[1].isdigit() else NUMBERS.index(m[1])
            return "above" if n > threshold else "within"


def period(text, cutoff):
    for m in re.finditer(r"\b(?:ended|returned|back|finished|ending|returning)"
                         r"(?: on| in)? (\d{4})(?:-(\d\d)-(\d\d))?\b", text):
        try:
            if not m[2] and int(m[1]) == cutoff.year and (cutoff.month, cutoff.day) != (1, 1):
                continue
            event = date(int(m[1]), int(m[2] or 1), int(m[3] or 1))
            return "prior" if event < cutoff else "current"
        except ValueError:
            continue
    for m in re.finditer(r"\b(?:ended|returned|back|finished|ending|returning)(?: on| in)? "
                         r"((?:\d{1,2} )?[a-z]{3,9} \d{4})\b", text):
        for fmt in ("%d %B %Y", "%d %b %Y", "%B %Y", "%b %Y"):
            try:
                event = datetime.strptime(m[1], fmt).date()
            except ValueError:
                continue
            if not fmt.startswith("%d") and event.replace(day=1) == cutoff.replace(day=1) and cutoff.day != 1:
                continue
            return "prior" if event < cutoff else "current"


def route(catalog, keys, question, session=None):
    """Caller supplies only current-event declarations, discarded after the turn."""
    hits = catalog.hits(keys)
    text = " ".join(question.lower().split())
    if (not matches("i|my|me|we|our|us", text)
            or matches("compare|comparison|versus|both|all categories|in general|differences", text)):
        return Decision()
    session = session or {}
    for hit in hits:
        section = hit["metadata"]["section_id"]
        policy = hit["text"].lower()

        def ask(field, prompt, options, stated):
            if not stated and session.get(field) in options:
                return Decision()
            if len(stated) == 1:
                return Decision()
            return Decision(field, prompt, hit["id"])

        if section == "AGT-05.2" and not matches("receipt|attachment|breakfast included|exchange rate", text) and matches("cap|limit|maximum|allowance|ceiling|how much|budget", text):
            for item in sorted(values(EXPENSES, text)):
                row = re.search(r"expense: " + item +
                                r".*?domestic: \$(\d+).*?international: \$(\d+)", policy)
                if row and row[1] != row[2]:
                    return ask("band", "Is this trip domestic or international?",
                               BANDS, values(BANDS, text))

        if section == "AGT-02.3" and matches("sick|ill|illness|unwell|sickness", text):
            rule = re.search(r"more than (\w+) consecutive scheduled sick days, send supporting documentation", policy)
            if rule and rule[1] in NUMBERS and not matches("where|who|whom|privately|once required", text) and matches(
                    "documents?|documentation|proof|certificate|paperwork|note|evidence", text):
                limit = NUMBERS.index(rule[1])
                band = duration(text, limit)
                return ask("absence", f"Did your absence exceed {limit} consecutive scheduled sick days?",
                           ("above", "within"), {band} if band else set())
            if matches("allowance|limit|entitled|how many|maximum|quota", text) and matches("leave|pay|paid|days|time", text):
                rows = re.findall(r"category: (\w+) \| maximum per calendar year: (\d+)", policy)
                if set(dict(rows)) == set(CATEGORIES) and len(set(dict(rows).values())) > 1:
                    return ask("category", "Is your appointment permanent, contractual or an internship?",
                               CATEGORIES, values(CATEGORIES, text))

        if section == "AGT-10.1" and matches("notice|resign|resigning|resignation", text) and matches(
                "how long|how much|how many|period|length|days", text):
            if "after confirmation" in policy and "during probation or extension" in policy:
                stated = values(CATEGORIES, text)
                choice = ask("category", "Is your appointment permanent, contractual or an internship?",
                             CATEGORIES, stated)
                if choice.field:
                    return choice
                if (next(iter(stated), session.get("category")) == "permanent"
                        and not matches("probation|probationary|confirmed|confirmation", text)):
                    return ask("stage", "Are you still on probation or already confirmed?", STAGES, set())

        if section == "AGT-05.3" and not matches("receipt|attachment|reimbursed|payment|approval", text) and matches("expenses?|claims?|reimbursement", text) and matches(
                "deadline|how long|due|file|submit|days|cutoff", text):
            rule = re.search(r"superseded rule:.*?trips ending from (\d\d \w{3} \d{4})", policy)
            if rule:
                cutoff = datetime.strptime(rule[1], "%d %b %Y").date()
                if not period(text, cutoff):
                    return ask("period", f"Did the trip end before {rule[1].title()} or on/after it?",
                               ("prior", "current"), set())
    return Decision()
