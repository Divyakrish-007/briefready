"""BriefReady rule-based analyser.

Reads one project request and sorts what it finds into three groups:
  confirmed - stated in plain words (exact wording kept as evidence)
  unclear   - mentioned, but too vague to act on
  missing   - a detail the request never mentions
"""
import re

_I = re.IGNORECASE


def _rx(pattern):
    return re.compile(pattern, _I)


_MONTHS = (
    r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|"
    r"aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
)
_DAYS = r"(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
_NUM = r"(?:\d+|a|an|one|two|three|four|five|six|seven|eight|ten|twelve)"
_COLOUR = (
    r"(?:red|blue|green|yellow|orange|purple|pink|black|white|grey|gray|navy|"
    r"teal|maroon|gold|golden|brown|violet|cyan|magenta|beige|saffron)"
)
_PAGE = (
    r"(?:home|about(?: us)?|contact(?: us)?|services?|pricing|blog|gallery|faq|"
    r"testimonials?|products?|shop|cart|checkout|team|careers)"
)
_DATE_PREFIX = r"(?:(?:by|before|on|until|due)\s+)?"
SLOTS = [
    {
        "key": "type", "label": "Project type", "priority": "high",
        "question": "What exactly should be built: a website, a web app, a mobile app, an online store or something else?",
        "explicit": [_rx(
            r"\b(?:e-?commerce(?: site| website| store)?|online (?:store|shop)|web ?shop|"
            r"landing page|portfolio(?: site| website)?|web ?app(?:lication)?|mobile app|"
            r"android app|ios app|web ?site|chatbot|game|plugin|logo design)\b")],
        "phrases": [(_rx(r"\b(?:app|application|software|tool)\b"),
                     "What kind of {term} is this: a website, a mobile app or a desktop tool?")],
    },
    {
        "key": "pages", "label": "Pages", "priority": "high",
        "question": "Which pages are needed? List each one (for example Home, About, Contact).",
        "explicit": [
            _rx(r"\b" + _PAGE + r"(?:\s*(?:,|&|\band\b)\s*" + _PAGE + r")+(?:\s+pages?)?\b"),
            _rx(r"\b" + _PAGE + r"\s+(?:page|screen)\b"),
            _rx(r"\b\d+\s+(?:static\s+|dynamic\s+)?(?:pages|screens)\b"),
        ],
        "phrases": [(_rx(
            r"\b(?:all|some|few|several|multiple|various|necessary|required|important|usual|"
            r"standard|basic|normal|other)(?:\s+(?:the|important|necessary|required|usual|"
            r"standard|basic))*\s+pages?\b"),
            "Which pages are needed? List each one (for example Home, About, Contact).")],
    },
    {
        "key": "features", "label": "Features", "priority": "high",
        "question": "Which exact features are required? List them and mark each as must-have or nice-to-have.",
        "explicit": [_rx(p) for p in (
            r"\b(?:log ?in|sign[- ]?(?:up|in)|registration|user accounts?|authentication)\b",
            r"\b(?:payments?|payment gateway|upi|razorpay|stripe|paypal|paytm)\b",
            r"\b(?:shopping cart|search(?: bar| function(?:ality)?)?|filters?|sorting)\b",
            r"\b(?:admin(?: panel| dashboard| login)?|cms|content management)\b",
            r"\b(?:booking|appointments?|reservations?|scheduling)\b",
            r"\b(?:contact form|enquiry form|inquiry form)\b",
            r"\b(?:live chat|chatbot|messaging|whatsapp(?: button| integration)?)\b",
            r"\b(?:notifications?|reminders?|email alerts?|newsletter|sms|otp)\b",
            r"\b(?:reviews?|ratings?|comments?)\b",
            r"\b(?:multi[- ]?lingual|multi[- ]?language|translations?|language switcher)\b",
            r"\b(?:responsive|mobile[- ]friendly|mobile[- ]responsive)\b",
            r"\b(?:analytics|reports?|statistics)\b",
            r"\b(?:seo|search engine optimi[sz]ation)\b",
            r"\b(?:dark mode|google maps?|maps? integration|store locator)\b",
            r"\b(?:social (?:media )?(?:links?|sharing|integration)|instagram feed)\b",
            r"\b(?:file uploads?|pdf export|downloads?)\b",
        )],
        "phrases": [(_rx(
            r"\b(?:all|some|few|several|multiple|various|necessary|required|important|usual|"
            r"standard|basic|normal|other|extra)(?:\s+(?:the|important|necessary|required|usual|"
            r"standard|basic))*\s+(?:features?|functionalit(?:y|ies)|functions?)\b"),
            "Which exact features are required? List them and mark each as must-have or nice-to-have.")],
    },
    {
        "key": "content", "label": "Content and assets", "priority": "medium",
        "question": "Who will write the text and provide the images, logo and videos?",
        "explicit": [
            _rx(r"\b(?:i|we|client)(?:'ll| will| shall| can)?\s+(?:provide|send|share|supply|give)\b"
                r"[^.\n;]{0,40}?\b(?:content|text|copy|images?|photos?|logo|videos?|material|pictures?)\b[^.\n;]{0,60}"),
            _rx(r"\b(?:content|copy|text|images?|photos?|logo|videos?)\s+(?:is|are|will be)\s+"
                r"(?:ready|provided|supplied|available|shared|sent)\b"),
            _rx(r"\b(?:content writing|copywriting)\b"),
        ],
        "phrases": [(_rx(r"\b(?:good|nice|proper|relevant|suitable|quality|enough|required)\s+"
                         r"(?:content|images?|photos?|text|copy)\b"),
                     "Who will write the text and provide the images, logo and videos?")],
    },
    {
        "key": "design", "label": "Look and feel", "priority": "medium",
        "question": "Any colours, logo, fonts or example sites to follow for the look and feel?",
        "explicit": [
            _rx(r"#[0-9a-f]{6}\b|#[0-9a-f]{3}\b"),
            _rx(r"\b" + _COLOUR + r"\b(?:\s*(?:,|&|/|\band\b)\s*" + _COLOUR +
                r"\b)*(?:\s+(?:theme|colou?rs?|palette|background|branding))?"),
            _rx(r"https?://[^\s,)]+|www\.[^\s,)]+"),
        ],
        "phrases": [],
    },
    {
        "key": "deadline", "label": "Timeline", "priority": "high",
        "question": "What is the delivery date, and is anything fixed (an event, a launch) behind it?",
        "explicit": [
            _rx(r"\b" + _DATE_PREFIX + r"\d{1,2}(?:st|nd|rd|th)?\s+(?:of\s+)?" + _MONTHS + r"\b(?:,?\s+\d{4})?"),
            _rx(r"\b" + _DATE_PREFIX + _MONTHS + r"\.?\s+\d{1,2}(?:st|nd|rd|th)?\b(?:,?\s+\d{4})?"),
            _rx(r"\b" + _DATE_PREFIX + r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"),
            _rx(r"\b(?:within|in|after)\s+(?:the\s+next\s+)?" + _NUM + r"\s*(?:business\s+)?(?:days?|weeks?|months?)\b"),
            _rx(r"\b(?:by|before|on|this|next)\s+" + _DAYS + r"\b"),
            _rx(r"\b(?:by|before)\s+(?:the\s+)?end\s+of\s+(?:the\s+|this\s+|next\s+)?(?:week|month|year|quarter)\b"),
            _rx(r"\b(?:by|before)\s+(?:tomorrow|tonight|next\s+week|next\s+month)\b"),
        ],
        "phrases": [],
    },
    {
        "key": "budget", "label": "Budget", "priority": "high",
        "question": "What is the budget, as a number or a range?",
        "explicit": [
            _rx(r"(?<![A-Za-z])(?:₹|rs\.?|inr|\$|usd|eur|€|£)\s?\d[\d,]*(?:\.\d+)?\s?"
                r"(?:k|lakhs?|lacs?|crores?)?(?![A-Za-z])"),
            _rx(r"\b\d[\d,]*(?:\.\d+)?\s?(?:k|lakhs?|lacs?|rupees|dollars|usd|inr)\b"),
            _rx(r"\bbudget\s+(?:is|of|around|about|approximately|up to|upto|max(?:imum)?)?\s*"
                r"(?:₹|rs\.?|\$)?\s?\d[\d,]*"),
        ],
        "phrases": [],
    },
    {
        "key": "platform", "label": "Platform and tools", "priority": "medium",
        "question": "Is there a preferred platform or tech stack (for example WordPress, Shopify, React), or is it open?",
        "explicit": [_rx(
            r"\b(?:wordpress|shopify|wix|webflow|squarespace|woocommerce|react(?: native)?|"
            r"angular|vue(?:\.js)?|next\.?js|node(?:\.?js)?|django|flask|laravel|php|flutter|"
            r"android|ios|iphone|python|java(?:script)?|html|mysql|mongodb|firebase)\b")],
        "phrases": [],
    },
    {
        "key": "audience", "label": "Audience", "priority": "low",
        "question": "Who will use this, and what is the main thing they need to do?",
        "explicit": [_rx(
            r"\b(?:for|to serve|aimed at|targeting)\s+(?:our\s+|the\s+|my\s+|local\s+)?(?:\w+\s+)?"
            r"(?:students|customers|clients|users|teachers|doctors|patients|parents|kids|children|"
            r"businesses|startups|farmers|shoppers|visitors|members|employees|freelancers|buyers|"
            r"sellers|women|men|youth|seniors)\b")],
        "phrases": [],
    },
    {
        "key": "hosting", "label": "Hosting and maintenance", "priority": "low",
        "question": "Who arranges the domain and hosting, and who maintains the product after launch?",
        "explicit": [_rx(
            r"\b(?:hosting|hosted|domain(?: name)?|deploy(?:ed|ment)?|maintenance|post[- ]launch|"
            r"after launch|ssl|backups?)\b")],
        "phrases": [],
    },
    {
        "key": "acceptance", "label": "Approval and revisions", "priority": "medium",
        "question": "How will you agree the work is done: who approves it, and how many revision rounds are included?",
        "explicit": [
            _rx(r"\b(?:\d+|one|two|three|unlimited)\s+(?:rounds?\s+of\s+)?(?:revisions?|rounds)\b"),
            _rx(r"\b(?:sign[- ]?off|approv(?:al|e|ed)|milestones?|acceptance criteria|revisions?)\b"),
        ],
        "phrases": [],
    },
]
_GENERAL = {"key": "general", "label": "Wording", "priority": "medium"}
_SLOT_BY_KEY = {s["key"]: s for s in SLOTS}
_SLOT_BY_KEY["general"] = _GENERAL
_SLOT_INDEX = {s["key"]: n for n, s in enumerate(SLOTS)}
_SLOT_INDEX["general"] = 50
_PRIORITY_RANK = {"high": 0, "medium": 1, "low": 2}

# (words, slot, question). "{term}" is replaced by the wording found in the request.
_VAGUE_TERMS = [
    (r"modern|latest|trendy|fancy|stylish|sleek|classy|neat|cool|awesome|catchy|premium|fresh|elegant",
     "design", "Which existing sites or brands match the “{term}” look you have in mind?"),
    (r"simple|clean|minimal(?:ist)?|basic|plain",
     "design", "What does “{term}” mean here: fewer pages, fewer features, or a plainer look?"),
    (r"attractive|beautiful|nice|good[- ]looking|eye[- ]catching|professional(?:[- ]looking)?",
     "design", "What would make it “{term}” for your audience? Share an example you like."),
    (r"quick(?:ly)?|asap|soon|urgent(?:ly)?|immediately|right away|as soon as possible",
     "deadline", "What is the exact delivery date, and is there a fixed event behind “{term}”?"),
    (r"cheap(?:ly)?|affordable|low[- ]cost|budget[- ]friendly|(?:low|small|tight|limited|flexible|reasonable)\s+budget",
     "budget", "What is the maximum budget, as a number?"),
    (r"user[- ]friendly|easy to use|easy",
     "general", "Who is the main user, and which one task must be easy for them?"),
    (r"fast|speedy",
     "general", "What counts as “{term}”? For example, a page loads in under 3 seconds."),
    (r"etc\.?|and so on|and more|things like that|something like|similar to|as needed|as required|whatever",
     "general", "Which items does “{term}” cover? List them so they can be confirmed."),
    (r"best|top[- ]notch|world[- ]class|high[- ]quality|good|proper(?:ly)?|everything",
     "general", "What does “{term}” mean in measurable terms?"),
]
_TERMS = [(_rx(r"\b(?:" + words + r")\b"), key, q) for words, key, q in _VAGUE_TERMS]
def _norm(s):
    return re.sub(r"\s+", " ", s).strip().strip(".,;:")


def _u16(text, i):
    """Index into the text as JavaScript counts it (UTF-16 code units)."""
    return len(text[:i].encode("utf-16-le")) // 2


def _candidates(text):
    for idx, slot in enumerate(SLOTS):
        for pat in slot["explicit"]:
            for m in pat.finditer(text):
                yield "confirmed", slot, m, None, idx
        for pat, question in slot["phrases"]:
            for m in pat.finditer(text):
                yield "unclear", slot, m, question, idx
    for pat, key, question in _TERMS:
        for m in pat.finditer(text):
            yield "unclear", _SLOT_BY_KEY[key], m, question, _SLOT_INDEX[key]


def _find_items(text):
    cands = []
    for status, slot, m, question, idx in _candidates(text):
        s, e = m.span()
        e = s + len(text[s:e].rstrip(" ,;:"))
        if e > s:
            cands.append((status, slot, s, e, question, idx))
    # Longest wording wins an overlap; ties go to confirmed, then to the earlier slot.
    cands.sort(key=lambda c: (-(c[3] - c[2]), 0 if c[0] == "confirmed" else 1, c[5], c[2]))
    taken, groups = [], {}
    for status, slot, s, e, question, idx in cands:
        if any(not (e <= ts or s >= te) for ts, te in taken):
            continue
        taken.append((s, e))
        value = _norm(text[s:e])
        g = groups.setdefault((status, slot["key"], value.lower()), {
            "status": status, "slot": slot["key"], "label": slot["label"],
            "value": value, "spans": [], "priority": slot["priority"],
            "question": question.format(term=value) if question else "",
        })
        g["spans"].append((s, e))
    return list(groups.values())


def _sort_key(it):
    first = min(it["spans"])[0] if it["spans"] else 0
    if it["status"] == "confirmed":
        return (0, _SLOT_INDEX[it["slot"]], first)
    if it["status"] == "unclear":
        return (1, first, 0)
    return (2, _PRIORITY_RANK[it["priority"]], _SLOT_INDEX[it["slot"]])


def _build_brief(items):
    confirmed = [i for i in items if i["status"] == "confirmed"]
    lines = ["PROJECT BRIEF (DRAFT)",
             "Confirmed details are quoted from the client's request. Nothing has been assumed.", ""]
    for slot in SLOTS:
        vals = [i["value"] for i in confirmed if i["slot"] == slot["key"]]
        lines.append(f"{slot['label']}: " + ("; ".join(vals) if vals else "Not confirmed yet"))
    checklist = [i["value"] for i in confirmed
                 if i["slot"] in ("pages", "features", "content", "hosting", "acceptance")]
    if checklist:
        lines += ["", "Deliverables checklist (from confirmed details)"]
        lines += [f"[ ] {v}" for v in checklist]
    asks = [i["question"] for i in items if i["status"] != "confirmed"]
    if asks:
        lines += ["", "Still to confirm with the client"]
        lines += [f"- {q}" for q in asks]
    return "\n".join(lines)


def analyse(text):
    items = _find_items(text)
    covered = {i["slot"] for i in items}
    for slot in SLOTS:
        if slot["key"] not in covered:
            items.append({"status": "missing", "slot": slot["key"], "label": slot["label"],
                          "value": "", "spans": [], "priority": slot["priority"],
                          "question": slot["question"]})
    items.sort(key=_sort_key)

    counters = {"confirmed": 0, "unclear": 0, "missing": 0}
    for it in items:
        counters[it["status"]] += 1
        it["id"] = f"{it['status'][0]}{counters[it['status']]}"

    brief = _build_brief(items)

    asking = [i for i in items if i["status"] != "confirmed"]
    asking.sort(key=lambda i: (_PRIORITY_RANK[i["priority"]], items.index(i)))
    questions = [{"id": i["id"], "priority": i["priority"], "slot": i["label"], "text": i["question"]}
                 for i in asking]

    for it in items:
        it["spans"] = [[_u16(text, s), _u16(text, e)] for s, e in sorted(it["spans"])]

    return {
        "items": items,
        "questions": questions,
        "brief": brief,
        "summary": {
            "confirmed": counters["confirmed"],
            "unclear": counters["unclear"],
            "missing": counters["missing"],
            "slots_total": len(SLOTS),
            "slots_confirmed": len({i["slot"] for i in items if i["status"] == "confirmed"}),
        },
    }
