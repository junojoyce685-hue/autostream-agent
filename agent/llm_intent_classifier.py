import re

VALID_CATEGORIES = {
    "price/plans",
    "resolution/4K",
    "ai_captions",
    "refund_policy",
    "support"
}

INTENT_RULES = {
    "high_intent": [
        "sign me up", "i want to start", "i want pro",
        "subscribe", "buy", "purchase", "get started",
        "ready to use", "start now", "for my channel",
        "i'm in", "lets do it", "this is good",
        "i want it", "sounds good", "let's go",
        "how do i sign up", "i'll take it", "count me in",
        "sign up", "register", "enroll", "join now"
    ],
    "price/plans": [
        "price", "pricing", "cost", "how much", "plan", "plans",
        "monthly", "annual", "yearly", "subscription", "tier",
        "cheap", "expensive", "afford", "fee", "rate", "features", "feature", "compare", "comparison", "options"
    ],
    "resolution/4K": [
        "4k", "hd", "resolution", "quality", "720p", "1080p",
        "video quality", "stream quality", "ultra hd", "uhd"
    ],
    "ai_captions": [
        "caption", "captions", "subtitle", "subtitles",
        "ai caption", "auto caption", "transcription", "transcript",
        "closed caption", "cc"
    ],
    "refund_policy": [
        "refund", "refunds", "cancel", "cancellation", "money back",
        "return", "charge", "dispute", "reimburse"
    ],
    "support": [
        "support", "help", "contact", "issue", "problem", "bug",
        "team", "assist", "reach out", "ticket", "customer service"
    ],
    "greeting": [
        "hi", "hello", "hey", "howdy", "good morning",
        "good evening", "good afternoon", "what's up", "sup",
        "how are you", "how r u", "yo"
    ]
}


def detect_intent(query: str) -> dict:
    query_lower = query.lower().strip()

    # 1. High-intent check first — highest priority
    for kw in INTENT_RULES["high_intent"]:
        if kw in query_lower:
            return {"intent": "high_intent", "category": None}

    # 2. Category keyword matching — product_query
    category_hits = {}
    for category, keywords in INTENT_RULES.items():
        if category in ("high_intent", "greeting"):
            continue
        hits = sum(1 for kw in keywords if kw in query_lower)
        if hits > 0:
            category_hits[category] = hits

    if category_hits:
        best_category = max(category_hits, key=category_hits.get)
        return {"intent": "product_query", "category": best_category}

    # 3. Greeting check
    for kw in INTENT_RULES["greeting"]:
        if kw in query_lower:
            return {"intent": "greeting", "category": None}

    # 4. Fallback
    return {"intent": "greeting", "category": None}