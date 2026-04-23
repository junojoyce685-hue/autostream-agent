import json
import re

with open("data/knowledge.json") as f:
    KB = json.load(f)

def show_plans():
    plan_details = []
    for plan in KB["plans"]:
        details = KB["plans"][plan]
        features = details["features"]

        feature_str = ", ".join(f"{k}: {v}" for k, v in features.items())

        plan_details.append(
            f"{plan.upper()}\n"
            f"Price: {details['price']}\n"
            f"Features: {feature_str}"
        )
    return "\n\n".join(plan_details)

def resolution_4K():
    basic = KB["plans"]["basic"]["features"]["resolution"]
    pro = KB["plans"]["pro"]["features"]["resolution"]

    return f"Resolution:\nBasic: {basic}\nPro: {pro}"

def ai_captions():
    basic = KB["plans"]["basic"]["features"]["ai_captions"]
    pro = KB["plans"]["pro"]["features"]["ai_captions"]

    return f"AI Captions:\nBasic: {basic}\nPro: {pro}"

def retrieve_response(category: str) -> str:
    if category == "price/plans":
        return show_plans()
    elif category == "resolution/4K":
        return resolution_4K()
    elif category == "ai_captions":
        return ai_captions()
    elif category == "refund_policy":
        return "Refund Policy: " + KB["policies"]["refund"]
    elif category == "support":
        return "Support Policy: " + KB["policies"]["support"]
    else:
        return "I'm not sure about that. Can you clarify?"
