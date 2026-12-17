"""Local Ollama customer-support analysis with validated, evidence-grounded output."""
import json
import requests

SENTIMENTS = {"Positive", "Negative", "Neutral"}
EMOTIONS = {"frustration", "anger", "disappointment", "confusion", "satisfaction", "relief", "neutral"}
ISSUES = {"billing", "delivery", "technical problem", "refund", "account access", "service quality", "other"}
TRENDS = {"improves", "deteriorates", "unchanged"}

SYSTEM = (
    "You are a careful customer-support quality analyst. Classify ONLY customer messages; "
    "agent replies are context, not customer evidence. Never treat an agent promise as "
    "confirmed resolution. Conditional acceptance with a deadline is not satisfaction. "
    "Negative sentiment alone does not justify escalation. Cite exact customer quotes. "
    "Return only a JSON object with the requested keys, no markdown. Do not copy examples. "
    "Confidence scores are estimates, not calibrated probabilities."
)


def preprocess(rows):
    result = []
    seen = set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        cid = str(row.get("conversation_id", "")).strip()
        if not cid or cid in seen:
            continue
        messages = []
        for msg in row.get("messages", []):
            if not isinstance(msg, dict):
                continue
            speaker = str(msg.get("speaker", "")).lower().strip()
            text = msg.get("text")
            if speaker in ("customer", "agent") and isinstance(text, str) and text.strip():
                messages.append({"speaker": speaker, "text": text.strip()})
        if not any(m["speaker"] == "customer" for m in messages):
            continue
        seen.add(cid)
        result.append({"conversation_id": cid, "messages": messages})
    return result


def _validate(data, conversation):
    if not isinstance(data, dict):
        raise ValueError("Response is not an object")
    customer = [m["text"] for m in conversation["messages"] if m["speaker"] == "customer"]
    labels = data.get("message_analysis")
    if not isinstance(labels, list) or len(labels) != len(customer):
        raise ValueError("Wrong number of customer classifications")
    for i, (entry, text) in enumerate(zip(labels, customer), 1):
        if not isinstance(entry, dict):
            raise ValueError("Message classification is not an object")
        if entry.get("sentiment") not in SENTIMENTS or entry.get("emotion") not in EMOTIONS:
            raise ValueError("Invalid sentiment/emotion")
        confidence = entry.get("confidence")
        if type(confidence) not in (float, int) or not 0 <= confidence <= 1:
            raise ValueError("Invalid confidence")
        evidence = entry.get("evidence")
        if not isinstance(evidence, str) or not evidence or evidence not in text:
            raise ValueError("Evidence must be quoted from its customer message")
        entry["customer_message_index"] = i
    if data.get("conversation_sentiment") not in SENTIMENTS:
        raise ValueError("Invalid overall sentiment")
    if data.get("sentiment_trend") not in TRENDS:
        raise ValueError("Invalid trend")
    if data.get("issue_category") not in ISSUES:
        raise ValueError("Invalid issue")
    if type(data.get("escalation_flag")) is not bool or type(data.get("conditional_acceptance")) is not bool:
        raise ValueError("Invalid boolean")
    if not isinstance(data.get("summary"), str) or not data["summary"].strip():
        raise ValueError("Missing summary")
    if not isinstance(data.get("escalation_reason"), str) or not data["escalation_reason"].strip():
        raise ValueError("Missing reason")
    evidence_list = data.get("escalation_evidence")
    if not isinstance(evidence_list, list):
        raise ValueError("Missing escalation evidence")
    for quote in evidence_list:
        if not isinstance(quote, str) or not quote or not any(quote in text for text in customer):
            raise ValueError("Invalid escalation evidence")
    if data["escalation_flag"] and not evidence_list:
        raise ValueError("Escalation requires evidence")
    if not data["escalation_flag"] and evidence_list:
        raise ValueError("No escalation evidence when unflagged")
    data["conversation_id"] = conversation["conversation_id"]
    return data


def _ask(model, base_url, prompt):
    response = requests.post(
        base_url.rstrip("/") + "/api/chat",
        json={
            "model": model,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0},
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=180,
    )
    response.raise_for_status()
    raw = response.json()["message"]["content"]
    return json.loads(raw), raw


def _retry(model, base_url, prompt, validate, logs, stage, max_attempts=3):
    last_error = "Unknown error"
    for attempt in range(1, max_attempts + 1):
        try:
            result, raw = _ask(model, base_url, prompt)
            logs.append({"stage": stage, "attempt": attempt, "prompt": prompt, "raw_model_response": raw})
            validate(result)
            return result, raw, prompt
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
            last_error = str(exc)
            logs.append({"stage": stage, "attempt": attempt, "error": last_error})
            prompt += "\nYour previous output failed validation: " + last_error + ". Return a corrected JSON object only."
    raise ValueError(f"{stage} failed after {max_attempts} attempts: {last_error}")


def _validate_message(result, text):
    if not isinstance(result, dict):
        raise ValueError("Expected a JSON object")
    if result.get("sentiment") not in SENTIMENTS or result.get("emotion") not in EMOTIONS:
        raise ValueError("Invalid sentiment or emotion")
    confidence = result.get("confidence")
    if type(confidence) not in (int, float) or not 0 <= confidence <= 1:
        raise ValueError("Invalid confidence")
    quote = result.get("evidence")
    if not isinstance(quote, str) or not quote or quote not in text:
        raise ValueError("Evidence must be an exact quote from this customer message")


def analyze(conversation, model="llama3.2:3b", base_url="http://localhost:11434"):
    """Classify customer messages independently, then analyze the conversation.

    Returns (validated_result, prompt_and_response_log), compatible with run_analysis.py.
    """
    customer = [m["text"] for m in conversation["messages"] if m["speaker"] == "customer"]
    if not customer:
        raise ValueError("No customer messages")
    logs = []
    labels = []
    for index, text in enumerate(customer, 1):
        prompt = (
            "Classify exactly ONE customer message. Return a JSON object with ONLY "
            "these keys: sentiment, emotion, confidence, evidence. "
            "Allowed sentiments: Positive, Negative, Neutral. "
            "Allowed emotions: frustration, anger, disappointment, confusion, satisfaction, relief, neutral. "
            "Confidence: number from 0 to 1. Evidence: nonempty EXACT substring of this customer message. "
            "Do not classify an agent. Do not return an array. "
            "Customer message: " + json.dumps(text, ensure_ascii=False)
        )
        result, _, _ = _retry(
            model, base_url, prompt,
            lambda r, t=text: _validate_message(r, t), logs, f"customer_message_{index}"
        )
        labels.append({
            "customer_message_index": index,
            "sentiment": result["sentiment"],
            "emotion": result["emotion"],
            "confidence": result["confidence"],
            "evidence": result["evidence"],
        })

    prompt = (
        "Analyze the entire support conversation. Classify sentiment based on CUSTOMER messages only; "
        "use agent replies only as context. Return a single JSON object with exactly these keys: "
        "conversation_sentiment (Positive/Negative/Neutral), sentiment_trend "
        "(improves/deteriorates/unchanged), issue_category "
        "(billing/delivery/technical problem/refund/account access/service quality/other), "
        "escalation_flag (boolean), escalation_reason (nonempty string), escalation_evidence "
        "(array of exact quotes from customer messages; [] if not escalated), "
        "conditional_acceptance (boolean), summary (nonempty string). "
        "Escalate only with specific evidence such as repeated unresolved contact, a deadline, "
        "a threat to complain, or a serious unresolved issue; negative sentiment alone is insufficient. "
        "Do not treat agent promises as proof of resolution. Conditional waiting is not satisfaction. "
        "Choose the actual issue category based on the conversation, not an example. "
        "Customer classifications: " + json.dumps(labels, ensure_ascii=False) +
        "\nFull conversation: " + json.dumps(conversation, ensure_ascii=False)
    )

    def normalize_reason(result):
        # A non-escalated conversation may legitimately have no reason from the LLM.
        # Fill only this administrative field, never invent escalation evidence.
        if isinstance(result, dict) and result.get("escalation_flag") is False:
            reason = result.get("escalation_reason")
            if not isinstance(reason, str) or not reason.strip():
                result["escalation_reason"] = "No escalation required based on customer evidence."

    def validate_overall(result):
        normalize_reason(result)
        if not isinstance(result, dict):
            raise ValueError("Overall response must be an object")
        candidate = dict(result)
        candidate["message_analysis"] = [dict(x) for x in labels]
        _validate(candidate, conversation)

    overall, raw, final_prompt = _retry(
        model, base_url, prompt, validate_overall, logs, "conversation_overall"
    )
    output = dict(overall)
    output["message_analysis"] = labels
    validated = _validate(output, conversation)
    return validated, {
        "conversation_id": conversation["conversation_id"],
        "model": model,
        "system_prompt": SYSTEM,
        "user_prompt": final_prompt,
        "raw_model_response": raw,
        "calls": logs,
    }
