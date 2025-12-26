from flask import Flask, render_template, request, redirect, session, jsonify, send_file
import pandas as pd
from model import DenguePredictor

from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

app = Flask(__name__)
app.secret_key = "dengue_secret_key"

# ---------------- LOAD DATA ----------------
df = pd.read_csv(
    "data/dengue_multicountry_synthetic.csv",
    parse_dates=["date"]
)

model = DenguePredictor()

users = {}

# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if email in users and users[email] == password:
            session["user"] = email
            return redirect("/dashboard")

        return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")

# ---------------- SIGNUP ----------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        users[request.form["email"]] = request.form["password"]
        return redirect("/")
    return render_template("signup.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    return render_template("dashboard.html")

# ---------------- API : DATA ----------------
@app.route("/api/data")
def get_data():
    country = request.args.get("country")
    region = request.args.get("region")

    sub = df[(df["country"] == country) & (df["region"] == region)]

    return jsonify({
        "dates": sub["date"].astype(str).tolist(),
        "cases": sub["cases"].tolist(),
        "temperature": sub["temperature"].tolist(),
        "rainfall": sub["rainfall"].tolist(),
        "humidity": sub["humidity"].tolist()
    })

# ---------------- API : PREDICTION ----------------
@app.route("/api/predict", methods=["POST"])
def predict():
    data = request.json
    forecast = model.forecast(data["country"], data["region"], steps=6)
    return jsonify(forecast)

# ---------------- ALERT SYSTEM ----------------
@app.route("/api/alert")
def alert():
    country = request.args.get("country")
    region = request.args.get("region")

    sub = df[(df["country"] == country) & (df["region"] == region)]
    if len(sub) == 0:
        return jsonify({"risk": "UNKNOWN"})

    latest = sub["cases"].iloc[-1]

    if latest > 50:
        return jsonify({"risk": "HIGH", "message": "🚨 High Dengue Risk!"})
    elif latest > 20:
        return jsonify({"risk": "MEDIUM", "message": "⚠️ Moderate Dengue Risk"})
    else:
        return jsonify({"risk": "LOW", "message": "✅ Dengue Risk Low"})

# ---------------- EXPORT PDF REPORT ----------------
@app.route("/export/pdf")
def export_pdf():
    country = request.args.get("country")
    region = request.args.get("region")

    sub = df[(df["country"] == country) & (df["region"] == region)]

    file_name = "Dengue_Report.pdf"
    doc = SimpleDocTemplate(file_name, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("<b>Dengue Outbreak Prediction Report</b>", styles["Title"]))
    story.append(Paragraph(f"Country: {country}", styles["Normal"]))
    story.append(Paragraph(f"Region: {region}", styles["Normal"]))
    story.append(Paragraph("<br/>", styles["Normal"]))

    story.append(Paragraph(
        "This report summarizes dengue outbreak trends and predictions using "
        "time-series ARIMA modeling for early warning and prevention.",
        styles["Normal"]
    ))

    story.append(Paragraph("<br/>", styles["Normal"]))

    story.append(Paragraph(f"Total Cases: {int(sub['cases'].sum())}", styles["Normal"]))
    story.append(Paragraph(f"Average Weekly Cases: {sub['cases'].mean():.2f}", styles["Normal"]))
    story.append(Paragraph(f"Maximum Weekly Cases: {int(sub['cases'].max())}", styles["Normal"]))

    doc.build(story)
    return send_file(file_name, as_attachment=True)

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
