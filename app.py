from flask import Flask, request
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def analyze_log(filepath):
    error_count = 0
    warning_count = 0

    with open(filepath, "r") as file:
        for line in file:
            if "ERROR" in line:
                error_count += 1
            elif "WARNING" in line:
                warning_count += 1

    return error_count, warning_count

@app.route("/", methods=["GET", "POST"])
def dashboard():
    result = ""

    if request.method == "POST":
        file = request.files.get("file")

        if file:
            filepath = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(filepath)

            errors, warnings = analyze_log(filepath)

            result = f"""
                <p><strong>Errors:</strong> {errors}</p>
                <p><strong>Warnings:</strong> {warnings}</p>
            """

    return f"""
    <html>
    <head>
        <title>Cloud Log Analyzer</title>
        <style>
            body {{
                font-family: Arial;
                background:#f4f6f8;
                text-align:center;
                padding-top:50px;
            }}
            .card {{
                background:white;
                width:500px;
                margin:auto;
                padding:30px;
                border-radius:12px;
                box-shadow:0 4px 12px rgba(0,0,0,0.1);
            }}
        </style>
    </head>
    <body>
        <div class="card">
            <h1>Cloud Log Analyzer</h1>

            <form method="POST" enctype="multipart/form-data">
                <input type="file" name="file" required>
                <br><br>
                <button type="submit">Analyze Log</button>
            </form>

            <div style="margin-top:20px;">
                {result}
            </div>
        </div>
    </body>
    </html>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)