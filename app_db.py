# app_db.py
import os
import sqlite3
from flask import Flask, jsonify, render_template_string, request, send_from_directory
from datetime import datetime

app = Flask(__name__)
DB = "incidents.db"
IMAGES_DIR = "incidents_images"
os.makedirs(IMAGES_DIR, exist_ok=True)

TEMPLATE = """
<!doctype html>
<html>
  <head><title>Incidents Dashboard</title></head>
  <body>
    <h1>Incidents (SQLite)</h1>
    <button onclick="createMock()">Add mock incident</button>
    <ul id="list"></ul>
    <script>
      async function load(){
        const r = await fetch('/incidents');
        const data = await r.json();
        const ul = document.getElementById('list');
        ul.innerHTML = '';
        data.forEach(i=>{
          const li = document.createElement('li');
          li.innerHTML = `<b>${i.type}</b> — ${new Date(i.timestamp).toLocaleString()} — conf: ${i.confidence}
            <br/>
            ${i.image ? "<img src='"+i.image+"' style='width:150px;margin-top:8px;'/>" : ""}
            <br/>
            <button onclick="ack(${i.id})" ${i.ack? "disabled": ""}>${i.ack? "Ack'd":"Acknowledge"}</button>
          `;
          ul.appendChild(li);
        });
      }
      async function ack(id){
        await fetch('/ack', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({id})});
        load();
      }
      async function createMock(){
        await fetch('/add_mock', {method:'POST'});
        load();
      }
      setInterval(load, 3000);
      load();
    </script>
  </body>
</html>
"""

def get_db_conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_conn()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            type TEXT,
            confidence REAL,
            image_path TEXT,
            acknowledged INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template_string(TEMPLATE)

@app.route('/incidents')
def list_incidents():
    conn = get_db_conn()
    cur = conn.execute('SELECT id,timestamp,type,confidence,image_path,acknowledged FROM incidents ORDER BY id DESC')
    rows = cur.fetchall()
    conn.close()
    items = []
    for r in rows:
        items.append({
            "id": r["id"],
            "timestamp": r["timestamp"],
            "type": r["type"],
            "confidence": r["confidence"],
            # serve the image via /images/<filename>
            "image": f"/images/{os.path.basename(r['image_path'])}" if r["image_path"] else None,
            "ack": bool(r["acknowledged"])
        })
    return jsonify(items)

@app.route('/images/<filename>')
def images(filename):
    return send_from_directory(IMAGES_DIR, filename)

@app.route('/add_mock', methods=['POST'])
def add_mock():
    # create a dummy image file (small text image) optionally
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fname = f"img_{ts}.txt"
    path = os.path.join(IMAGES_DIR, fname)
    with open(path, "w") as f:
        f.write("This is a placeholder image file for demo.")
    conn = get_db_conn()
    conn.execute("INSERT INTO incidents (timestamp, type, confidence, image_path) VALUES (?, ?, ?, ?)",
                 (datetime.now().isoformat(), "mock_person", 0.78, path))
    conn.commit()
    conn.close()
    return jsonify({"status":"ok"})

@app.route('/ack', methods=['POST'])
def ack():
    data = request.get_json()
    iid = data.get("id")
    conn = get_db_conn()
    conn.execute("UPDATE incidents SET acknowledged = 1 WHERE id = ?", (iid,))
    conn.commit()
    conn.close()
    return jsonify({"status":"ok"})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
