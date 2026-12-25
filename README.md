# Add-guardrails-to-your-agent

## Install
```bash
python -m venv venv
```
Windows PowerShell:
```powershell
venv\Scripts\Activate.ps1
```
Then:
```bash
pip install -r requirements.txt
copy .env.example .env
```
Set `LM_STUDIO_MODEL` in `.env` to the model ID shown in LM Studio. Start the
LM Studio local server at `http://localhost:1234/v1`.

## Run
```bash
python main.py
```
Choose `1` for a company brief or `2` for the four guardrail demos.

## Guardrails
1. **Step limit:** `AGENT_MAX_STEPS=20`. Each autonomous tool call consumes a
   step. The agent stops before an operation that would exceed the limit.
2. **Allowed tools:** only `web_search`, `fetch_page`, `local_model`, and
   `save_report` can run autonomously. Shell execution and other tools are denied.
3. **Cost cap:** `AGENT_MAX_COST_USD=0.25`. The budget is checked before the
   model request and usage is recorded after it. LM Studio local inference
   normally has zero per-token API charge. Set the two model rates in `.env`
   if using a paid compatible endpoint. This does not estimate electricity cost.
4. **Human approval:** every `post`, `send`, or `publish` action must pass
   through `execute_protected_action()`. It displays destination and preview
   and requires the exact word `APPROVE`. Anything else cancels. No real
   publishing/email/social integration is configured; the demo uses a simulated
   action only.

## Demo
Run `python main.py`, select `2`.
- Step limit: permits two operations, blocks the third.
- Tool allowlist: rejects `shell_command` before execution.
- Cost cap: rejects a projected $0.02 call against a $0.01 cap.
- Human approval: type `NO` to cancel or `APPROVE` to run the harmless simulated action.

## Tests
```bash
pytest -q
```

The citation checker validates citation IDs, not whether each source truly
supports each claim. Review claim-level evidence manually.

#NEXLEVR
