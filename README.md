# PlantCare (API + ML Enabled)

Real OpenAI integration for text + a PlantVillage leaf disease model that downloads on first run.

## Setup
```bash
cd PlantCare
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# .env
echo "OPENAI_API_KEY=sk-xxxx" > .env
# Optional overrides:
# OPENAI_MODEL=gpt-4o-mini
# MODEL_URL=<custom .pth URL>
# MODEL_PATH=instance/plant_disease_model.pth
# MODEL_LABELS=instance/plant_disease_labels.json

python app.py
# open http://localhost:5000
```

## Notes
- First leaf-analysis may download model weights; they are cached under `instance/` (see env above).
- If you prefer a different trained PlantVillage model, set `MODEL_URL` and (optionally) `MODEL_LABELS` JSON to match classes.
- If `OPENAI_API_KEY` is not set, app falls back to sensible defaults so the UI still works.
- Data is stored in `instance/app.db` (SQLite). Delete it to reset.
```