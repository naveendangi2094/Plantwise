import os
from dotenv import load_dotenv

load_dotenv()

# OpenAI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

# Flask
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")

# SQLite
SQLITE_PATH = os.getenv("SQLITE_PATH", "instance/app.db")

# ML model
MODEL_URL = os.getenv("MODEL_URL", "https://huggingface.co/datasets/plantvillage/plant_disease/resolve/main/models/plantvillage_mobilenet_v2.pth")
MODEL_PATH = os.getenv("MODEL_PATH", "instance/plant_disease_model.pth")
MODEL_LABELS = os.getenv("MODEL_LABELS", "instance/plant_disease_labels.json")