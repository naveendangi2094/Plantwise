import os
from typing import Dict, Any
from .config import OPENAI_API_KEY, OPENAI_MODEL
from openai import OpenAI
import base64
import markdown

_openai_client = None
def _get_openai():
    global _openai_client
    if _openai_client is not None:
        return _openai_client
    if not OPENAI_API_KEY:
        return None
    try:
        # OpenAI's official SDK (>=1.0 uses OpenAI() client)
        from openai import OpenAI
        _openai_client = OpenAI(api_key=OPENAI_API_KEY)
        return _openai_client
    except Exception:
        return None

def _fallback_text(topic: str) -> str:
    t = topic.strip().capitalize() or "Your plant"
    return (
        f"{t}: Quick practical tips\n"
        f"- Water: Keep soil slightly moist; avoid overwatering.\n"
        f"- Light: Bright, indirect light is safe for most houseplants.\n"
        f"- Soil: Well-draining mix with perlite.\n"
        f"- Extras: Inspect for pests weekly; rotate pot for even growth."
    )


# Generate
def generate_text(prompt: str):
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    try:
        # Generate AI text
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "Generate plant content in Markdown format with headings, lists, bold text, and sections like Overview, Description, Care Tips, Conclusion."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
        )
        markdown_text = response.choices[0].message.content.strip()

        html_text = markdown.markdown(
            markdown_text,
            extensions=["fenced_code", "tables", "nl2br"]  # nl2br preserves line breaks
        )
        html_text = f'<div class="prose prose-invert">{html_text}</div>'
        return {
            "title": "Generated Plant Guide",
            "summary": html_text,
            "care_tips": None
        }
    except Exception as e:
        return {
            "title": "Error",
            "summary": f"<p>Something went wrong: {str(e)}</p>",
            "care_tips": None
        }


# Plant Care
def plant_care_for(plant_name: str):
    import json, re, os
    
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    prompt = f"""Give structured plant care tips for {plant_name}.
Respond in strict JSON with keys: plant, watering, sunlight, soil, fertilizer, pruning, pests."""

    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    text = resp.choices[0].message.content.strip()
    match = re.search(r"\{.*\}", text, re.S)
    if match:
        text = match.group(0)
    try:
        data = json.loads(text)
    except Exception:
        data = {"plant": plant_name, "tips": text}
    return data


# Disease Detection
def predict_disease(img_input) -> dict:

    import base64, json, re
    if hasattr(img_input, "read"):
        img_bytes = img_input.read()
        img_input.seek(0)
    else:
        img_bytes = img_input
    client = _get_openai()
    if not client:
        return {"error": "OpenAI API not configured."}
    b64_img = base64.b64encode(img_bytes).decode("utf-8")
    data_url = f"data:image/png;base64,{b64_img}"
    prompt = """Analyze the leaf image and return **only JSON** with:
            {
                "status": "Healthy or Diseased",
                "likely_disease": "Name of disease if any, otherwise '-'",
                "confidence": "Confidence between 0 and 1",
                "symptoms": "List main symptoms observed, otherwise '-'",
                "causes": "List possible causes, otherwise '-'",
                "remedies": "List practical remedies (organic + chemical), otherwise '-'"
            }
            Strictly output valid JSON, no extra text.
            """
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a plant pathology expert."},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": data_url}},
                    ],
                },
            ],
            temperature=0.2,
        )
        text = resp.choices[0].message.content.strip()
        print("🔍 RAW GPT OUTPUT:\n", text)
        match = re.search(r"\{.*\}", text, re.S)
        if match:
            text = match.group(0)
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {
                "status": "Unknown",
                "likely_disease": "-",
                "confidence": 0,
                "symptoms": "-",
                "causes": "-",
                "remedies": "-",
                "raw_output": text
            }
    except Exception as e:
        return {"error": str(e)}

