# flask_mock.py
from flask import Flask, jsonify, render_template_string
from datetime import datetime

app = Flask(__name__)

TEMPLATE = """
<!doctype html>
<html>
  <head><title>Mock Dashboard</title></head>
  <body>
    <h1>Mock Incidents</h1>
    <ul id="list"></ul>
    <script>
      async function load(){
        const r = await fetch('/incidents');
        const data = await r.json();
        const ul = document.getElementById('list');
        ul.innerHTML = '';
        data.forEach(i=>{
          const li = document.createElement('li');
          li.textContent = `${i.timestamp} — ${i.type} — confidence: ${i.confidence}`;
          ul.appendChild(li);
        });
      }
      load();
      setInterval(load, 3000);
    </script>
  </body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(TEMPLATE)

@app.route('/incidents')
def incidents():
    # mock data
    return jsonify([
        {"id":1, "timestamp": datetime.now().isoformat(), "type":"person_detected", "confidence":0.87},
        {"id":2, "timestamp": datetime.now().isoformat(), "type":"motion", "confidence":0.45}
    ])

if __name__ == "__main__":
    app.run(debug=True)
