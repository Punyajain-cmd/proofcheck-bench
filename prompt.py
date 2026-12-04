SYSTEM = "You are a careful mathematician who checks solutions and proofs."
def build_prompt(item):
    return (
      "Below is a math problem (or theorem) and a step-by-step solution (or proof). Decide whether it is fully correct or contains an error. "
      "If it contains an error, give the number of the FIRST step that is wrong.\n\n"
      f"Problem/Theorem: {item['theorem']}\n\nSolution/Proof:\n{item['proof_text']}\n\n"
      "Answer with a single line of JSON and nothing else, in exactly this form:\n"
      '{"verdict": "correct" or "flawed", "first_error_step": <step number, or null if correct>}'
    )
import json, re
def parse(text):
    for m in re.finditer(r"\{[^{}]*\}", text):
        try: d = json.loads(m.group(0))
        except Exception: continue
        v = str(d.get("verdict", "")).strip().lower()
        if v in ("correct", "flawed"):
            s = d.get("first_error_step")
            if isinstance(s, str) and s.strip().isdigit(): s = int(s)
            if not isinstance(s, int): s = None
            return v, s
    return None, None
