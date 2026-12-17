# NLP Applications Assignment 1 - PS-4

## Scope
Local LLM-based sentiment and emotion analysis of customer-support conversations, using Ollama, Python and Streamlit. The 50 sample conversations are **synthetic demonstration data**, not collected real-world conversations. **Replace with 50 anonymized or permitted real conversations before final submission if the assessor interprets "collect" as real data.** No LLM outputs are fabricated: results are generated when the model is run.

## Windows PowerShell setup (Prayogshala Virtual Lab)
1. Install Python 3.11 or 3.12 and Ollama in the lab environment, subject to lab permissions. Ensure `python` and `ollama` are on PATH.
2. Open PowerShell in this project folder:
   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ollama pull llama3.2:3b
   ```
   If Python 3.11 is not installed, use `py -3.12 -m venv .venv` if available. If script execution is blocked, run `.venv\Scripts\python.exe` instead of `python` in the commands below.
3. Start Ollama locally (`ollama serve` in a second terminal if not already running).
4. Analyze five examples: `python run_analysis.py --limit 5`
5. Analyze all 50: `python run_analysis.py`
6. Challenge case: `python run_analysis.py --input data/challenge.json`
7. Dashboard: `python -m streamlit run dashboard.py`
8. Tests: `python -m unittest test_project.py`

**Important:** each analysis command replaces outputs/results.json. To keep the 50-conversation dashboard, run all 50 again after the challenge or save a copy first. The model download needs internet once; inference thereafter is local. Model processing can be slow on a CPU. No API key, cloud account, or Prefect required. If the lab prohibits Ollama installation, ask the lab administrator for an approved local model runtime.

## Dataset schema
`[{"conversation_id":"SUP-001","messages":[{"speaker":"customer","text":"..."},{"speaker":"agent","text":"..."}]}]`.
Preserves original message order and speaker labels. Removes duplicate IDs and empty/invalid messages. Do not upload personally identifying customer details.

## Generated outputs
- `outputs/results.json`: validated structured classifications and evidence
- `outputs/model_prompts_and_responses.json`: exact prompts and actual raw model replies
- `outputs/errors.json`: failures to investigate, not silently fabricated classifications
- Dashboard with sentiment, trends, escalation categories and per-message evidence

## Escalation logic
The LLM must cite exact customer quotes supporting escalation. Negative sentiment alone is insufficient. Repeated unresolved contact, deadlines/threats, and unresolved serious issues may warrant human review. A promised investigation is not proof of resolution. Confidence is uncalibrated.

## Challenge expected interpretation (verify against actual model output)
- First customer message: Negative, frustration; repeated unresolved billing contact.
- Second: Negative, disappointment/frustration; earlier promise unfulfilled, urgent correction requested.
- Third: Neutral or Negative, cautious/conditional acceptance, **not satisfaction**; deadline tomorrow.
- Overall: Negative, broadly unchanged unresolved dissatisfaction, with limited procedural progress.
- Billing; human follow-up warranted because repeated unresolved contacts plus a specific deadline, not merely because sentiment is negative.

## Submission checklist
- Run at least five conversations plus challenge on the actual local LLM.
- Capture model output JSON, dashboard, command execution and prompts/responses.
- Capture a genuine **Prayogshala Virtual Lab portal screenshot showing your student credentials**; do not fabricate it. Redact secrets and irrelevant personal data.
- Include the permitted/anonymized dataset and document its source/permission.
- Report limitations: synthetic examples, LLM output variability, uncalibrated confidence, possible model schema errors.
