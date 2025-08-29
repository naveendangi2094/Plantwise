import time
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from utils.db import init_db, add_record, list_records, get_record
from utils.images import to_data_url
from utils.ai import generate_text, plant_care_for, predict_disease
from utils.config import SECRET_KEY
import json


# Initilaize Flask & db
app = Flask(__name__, instance_relative_config=True)
app.secret_key = SECRET_KEY
init_db()

#Route Home
@app.route("/")
def index():
    return render_template("index.html")

#Route Generate
@app.route("/generate", methods=["GET", "POST"])
def generate():
    result = None
    prompt = ""
    if request.method == "POST":
        prompt = request.form.get("prompt", "").strip()
        if prompt:
            result = generate_text(prompt)
    return render_template("generate.html", prompt=prompt, result=result)


#Route Care
@app.route("/care", methods=["GET", "POST"])
def care():
    tips = None
    plant = None
    if request.method == "POST":
        plant = request.form.get("plant_name", "").strip()
        if not plant:
            flash("Enter a plant name.", "error")
            return redirect(url_for("care"))
        tips = plant_care_for(plant)
        add_record("care", plant, None, tips)
    return render_template("care.html", tips=tips, plant=plant)


#Route Detect 
@app.route('/detect', methods=['GET', 'POST'])
def detect():
    result = None
    preview_url = None
    if request.method == 'POST':
        file = request.files.get('image')
        if file and file.filename:
            img_bytes = file.read()
            file.seek(0)

            # Convert to preview URL
            preview_url = to_data_url(img_bytes)

            # Run prediction with raw bytes (as expected by ai.py)
            result = predict_disease(img_bytes)

            # Save record
            add_record(
                kind='disease',
                input_text='',
                image_data_url=preview_url,
                output_json=json.dumps(result))
    return render_template('detect.html', result=result, preview_url=preview_url)


# Route history
@app.route("/history")
def history():
    records = list_records(limit=200)
    return render_template("history.html", records=records)

@app.route("/detail/<int:rec_id>")
def detail(rec_id: int):
    record = get_record(rec_id)
    if not record:
        flash("Record not found.", "error")
        return redirect(url_for("history"))
    return render_template("detail.html", record=record)

@app.get("/api/health")
def api_health():
    return jsonify({"ok": True, "time": int(time.time())})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
