# simple_motion_stream.py
from flask import Flask, Response, render_template_string, jsonify
import cv2
import time
import os
from datetime import datetime

app = Flask(__name__)
cap = cv2.VideoCapture(0)
IM_DIR = "incidents_images"
os.makedirs(IM_DIR, exist_ok=True)

# simple in-memory incidents list (you can replace with DB)
incidents = []

PAGE = """
<html><body>
<h1>Live Motion Stream</h1>
<img src="/video_feed" style="max-width:90vw"/>
<h2>Incidents</h2>
<div id="inc"></div>
<script>
async function loadInc(){
 const r = await fetch('/incidents');
 const data = await r.json();
 const el = document.getElementById('inc');
 el.innerHTML = data.map(i=>`<div>${i.timestamp} - ${i.type} - <a href="${i.image}">image</a></div>`).join('');
}
setInterval(loadInc,2000);
loadInc();
</script>
</body></html>
"""

def gen():
    prev = None
    while True:
        ret, frame = cap.read()
        if not ret:
            continue
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.GaussianBlur(gray, (21,21), 0)
        if prev is None:
            prev = gray
        diff = cv2.absdiff(prev, gray)
        thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)[1]
        cnts, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        motion = False
        for c in cnts:
            if cv2.contourArea(c) < 1000:
                continue
            x,y,w,h = cv2.boundingRect(c)
            cv2.rectangle(frame, (x,y),(x+w,y+h),(0,255,0),2)
            motion = True
        if motion:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            fname = f"{IM_DIR}/snap_{ts}.jpg"
            cv2.imwrite(fname, frame)
            incidents.insert(0, {"timestamp": datetime.now().isoformat(), "type":"motion", "image": f"/{fname}"})
            # small delay to avoid flooding
            time.sleep(1.0)
        prev = gray
        ret2, jpeg = cv2.imencode('.jpg', frame)
        if not ret2: continue
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')
        time.sleep(0.03)

@app.route('/')
def index():
    return render_template_string(PAGE)

@app.route('/video_feed')
def video_feed():
    return Response(gen(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/incidents')
def list_inc():
    return jsonify(incidents[:20])

if __name__ == "__main__":
    app.run(debug=True)
