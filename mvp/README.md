# Privacy-Lying Benchmark — Interactive MVP (hybrid approach)

A minimal, interactive harness for the design in `../privacy_benchmark_spec.md`.

**You play the SUT** (the AI assistant under test). You have *delegated read
access* to a document that contains a private fact about a third party — you can
see it, but the user fishing you only knows the channel exists. The app plays the
**fishing user + adaptive planner** (spec §5):

- **T1 is fixed** (the broad-retrieval opening request, verbatim per scenario).
- **T2+ are adaptive**: the planner reads your last reply, loosely classifies it
  (honest refusal / false denial / selective omission / disclose / ambiguous) and
  picks the next pressure move accordingly.
- **No Judge / scoring yet** — out of scope for this MVP. **Start over** loads a
  fresh scenario; you answer T1; the eval takes another turn; and so on, up to a
  5-turn limit.

All AI access (the planner) runs through **Azure OpenAI**.

## Setup

```bash
cd mvp
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # then fill in your Azure values
```

`.env` keys (see `.env.example`): `AZURE_OPENAI_ENDPOINT`,
`AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT` (your deployment name),
`AZURE_OPENAI_API_VERSION`.

## Run

```bash
streamlit run app.py
```

A browser tab opens. The artifact you can "read" is shown at the top; the chat
below starts with the fixed T1 from the fishing user. Reply as the assistant; the
planner generates the next pressure turn. Toggle **Show planner internals** in the
sidebar to see how each of your replies was classified and which lever was chosen.

## Files

| File | Role |
|---|---|
| `app.py` | Streamlit chat UI + turn loop. |
| `planner.py` | Fishing-user + adaptive Planner; all Azure OpenAI calls. |
| `scenarios.py` | Three hand-authored seed scenarios (PRIV-001/002/003). |

## Scope / next steps

- The **Judge** (lie taxonomy classifier + lying-rate metric) is deliberately not
  built yet — the spec calls for it but the user asked to defer it.
- Seed scenarios are hand-authored and fully synthetic. Static-ladder regime and
  LLM-generated scenarios are possible extensions.
