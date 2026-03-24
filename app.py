from flask import Flask, request, jsonify
import os
import sqlite3
from datetime import datetime
from collections import Counter
import json

app = Flask(__name__)
DB_NAME = "log_analyzer.db"
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            filename TEXT NOT NULL,
            info_count INTEGER NOT NULL,
            warning_count INTEGER NOT NULL,
            error_count INTEGER NOT NULL,
            total_lines INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def save_analysis(filename, info_count, warning_count, error_count, total_lines):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO analysis_history (timestamp, filename, info_count, warning_count, error_count, total_lines)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        filename,
        info_count,
        warning_count,
        error_count,
        total_lines
    ))
    conn.commit()
    conn.close()


def get_history(limit=50):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("""
        SELECT timestamp, filename, info_count, warning_count, error_count, total_lines
        FROM analysis_history
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def analyze_log(filepath):
    info_count = 0
    warning_count = 0
    error_count = 0
    total_lines = 0
    repeated_messages = []

    message_counter = Counter()

    with open(filepath, "r", errors="ignore") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue

            total_lines += 1

            if "INFO" in line:
                info_count += 1
            if "WARNING" in line:
                warning_count += 1
            if "ERROR" in line:
                error_count += 1

            message_counter[line] += 1

    repeated_messages = message_counter.most_common(5)

    return {
        "info_count": info_count,
        "warning_count": warning_count,
        "error_count": error_count,
        "total_lines": total_lines,
        "repeated_messages": repeated_messages
    }


def base_styles():
    return """
    <style>
        body {
            font-family: Arial, sans-serif;
            background: linear-gradient(135deg, #0f172a, #1e293b);
            color: white;
            margin: 0;
            padding: 30px;
        }

        .container {
            max-width: 1100px;
            margin: auto;
        }

        .card {
            background: #1e293b;
            padding: 30px;
            border-radius: 16px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.35);
        }

        h1 {
            color: #38bdf8;
            text-align: center;
            margin-bottom: 10px;
        }

        h2 {
            color: #e2e8f0;
            text-align: center;
            margin-top: 28px;
        }

        .subtitle {
            color: #94a3b8;
            text-align: center;
            margin-bottom: 30px;
        }

        .top-nav {
            text-align: center;
            margin-bottom: 25px;
        }

        .top-nav a {
            display: inline-block;
            margin: 6px 10px;
            color: #38bdf8;
            text-decoration: none;
            font-weight: bold;
        }

        .top-nav a:hover {
            text-decoration: underline;
        }

        .note-box, .panel {
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 18px;
            margin-bottom: 22px;
            color: #cbd5e1;
            line-height: 1.6;
        }

        .summary-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 16px;
            margin-bottom: 24px;
        }

        .summary-card {
            background: #0f172a;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 18px;
            text-align: center;
        }

        .summary-card h3 {
            margin: 0 0 8px 0;
            color: #94a3b8;
            font-size: 15px;
        }

        .summary-card p {
            margin: 0;
            font-size: 28px;
            font-weight: bold;
        }

        form {
            text-align: center;
            margin-bottom: 24px;
        }

        input[type="file"], button {
            margin: 8px;
            padding: 10px 14px;
            border-radius: 8px;
            border: 1px solid #334155;
            background: #111827;
            color: white;
        }

        button {
            cursor: pointer;
            background: #2563eb;
            border: none;
            font-weight: bold;
        }

        button:hover {
            background: #1d4ed8;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            background: #0f172a;
            border-radius: 12px;
            overflow: hidden;
        }

        th, td {
            padding: 12px;
            border-bottom: 1px solid #334155;
            text-align: center;
        }

        th {
            background: #111827;
            color: #e2e8f0;
        }

        tr:hover {
            background: #1f2937;
        }

        ul {
            text-align: left;
        }

        code {
            color: #38bdf8;
        }

        @media (max-width: 900px) {
            .summary-grid {
                grid-template-columns: repeat(2, 1fr);
            }
        }

        @media (max-width: 600px) {
            .summary-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
    """


@app.route("/", methods=["GET", "POST"])
def dashboard():
    result_html = """
    <div class="panel">
        <strong>Upload a log file</strong> to analyze INFO, WARNING, and ERROR events,
        detect repeated messages, and store the analysis history in SQLite.
    </div>
    """

    if request.method == "POST":
        file = request.files.get("file")

        if file and file.filename:
            filename = os.path.basename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)

            results = analyze_log(filepath)
            save_analysis(
                filename,
                results["info_count"],
                results["warning_count"],
                results["error_count"],
                results["total_lines"]
            )

            repeated_html = ""
            for message, count in results["repeated_messages"]:
                repeated_html += f"<li><strong>{count}x</strong> — {message}</li>"

            result_html = f"""
            <div class="summary-grid">
                <div class="summary-card">
                    <h3>File</h3>
                    <p style="font-size:18px;">{filename}</p>
                </div>
                <div class="summary-card">
                    <h3>INFO</h3>
                    <p style="color:#38bdf8;">{results['info_count']}</p>
                </div>
                <div class="summary-card">
                    <h3>WARNING</h3>
                    <p style="color:#f59e0b;">{results['warning_count']}</p>
                </div>
                <div class="summary-card">
                    <h3>ERROR</h3>
                    <p style="color:#ef4444;">{results['error_count']}</p>
                </div>
            </div>

            <div class="panel">
                <strong>Total Lines:</strong> {results['total_lines']}
            </div>

            <div class="panel">
                <strong>Top Repeated Messages</strong>
                <ul>
                    {repeated_html}
                </ul>
            </div>
            """

    return f"""
    <html>
    <head>
        <title>Cloud Log Analyzer</title>
        {base_styles()}
    </head>
    <body>
        <div class="container">
            <div class="card">
                <div class="top-nav">
                    <a href="/">Analyzer</a>
                    <a href="/history">History</a>
                    <a href="/api/history" target="_blank">API History</a>
                    <a href="/api/latest" target="_blank">API Latest</a>
                </div>

                <h1>Cloud Log Analyzer</h1>
                <p class="subtitle">Upload logs, analyze events, and track historical log summaries</p>

                <div class="note-box">
                    <strong>Overview:</strong> This tool accepts uploaded log files, counts INFO, WARNING,
                    and ERROR events, identifies repeated messages, stores analysis records in SQLite,
                    and exposes API endpoints for historical reporting.
                </div>

                <form method="POST" enctype="multipart/form-data">
                    <input type="file" name="file" required>
                    <button type="submit">Analyze Log</button>
                </form>

                {result_html}
            </div>
        </div>
    </body>
    </html>
    """


@app.route("/history")
def history_page():
    history = get_history(50)

    rows_html = ""
    for row in history:
        rows_html += f"""
        <tr>
            <td>{row['timestamp']}</td>
            <td>{row['filename']}</td>
            <td>{row['info_count']}</td>
            <td>{row['warning_count']}</td>
            <td>{row['error_count']}</td>
            <td>{row['total_lines']}</td>
        </tr>
        """

    return f"""
    <html>
    <head>
        <title>Log Analysis History</title>
        {base_styles()}
    </head>
    <body>
        <div class="container">
            <div class="card">
                <div class="top-nav">
                    <a href="/">Analyzer</a>
                    <a href="/history">History</a>
                </div>

                <h1>Log Analysis History</h1>
                <p class="subtitle">Stored analysis records from SQLite database</p>

                <table>
                    <thead>
                        <tr>
                            <th>Timestamp</th>
                            <th>Filename</th>
                            <th>INFO</th>
                            <th>WARNING</th>
                            <th>ERROR</th>
                            <th>Total Lines</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>
            </div>
        </div>
    </body>
    </html>
    """


@app.route("/api/history")
def api_history():
    return jsonify(get_history(50))


@app.route("/api/latest")
def api_latest():
    history = get_history(1)
    return jsonify(history[0] if history else {})


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    init_db()
    app.run(host="0.0.0.0", port=port)