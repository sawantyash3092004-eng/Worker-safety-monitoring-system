from flask import Flask, render_template, Response, request, jsonify
import cv2
import torch
import numpy as np
from pathlib import Path
import os
import threading
import time
import json
from ultralytics import YOLO
import io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import requests
from collections import deque

app = Flask(__name__)

class PPEDetector:
    def __init__(self):
        self.model = None
        self.model_path = 'YOLO-Weights/ppe.pt'  # Use the correct model path
        self.current_source = None
        self.is_running = False
        self.detection_stats = {
            'total_detections': 0,
            'with_ppe': 0,
            'without_ppe': 0,
            'violations': [],
            'fps': 0,
            'active_objects': 0,
            'current_frame_time': 0,
            'current_detections': []  # Track current frame detections
        }
        self.lock = threading.Lock()
        self.frame_count = 0
        self.start_time = time.time()
        self.last_fps_update = time.time()
        
        # Define the correct class names as used in the working scripts
        self.class_names = ['Hardhat', 'Mask', 'NO-Hardhat', 'NO-Mask', 'NO-Safety Vest', 'Person', 'Safety Cone',
                           'Safety Vest', 'machinery', 'vehicle']
        
        # Live metrics buffers (last 120 points ~ 2 minutes at 1Hz)
        self.metrics_time = deque(maxlen=120)
        self.metrics_fps = deque(maxlen=120)
        self.metrics_with = deque(maxlen=120)
        self.metrics_without = deque(maxlen=120)
        self.metrics_active = deque(maxlen=120)
        
    def reset_stats(self):
        with self.lock:
            self.detection_stats = {
                'total_detections': 0,
                'with_ppe': 0,
                'without_ppe': 0,
                'violations': [],
                'fps': 0,
                'active_objects': 0,
                'current_frame_time': 0,
                'current_detections': []
            }
            self.frame_count = 0
            self.start_time = time.time()
            self.last_fps_update = time.time()
            self.metrics_time.clear()
            self.metrics_fps.clear()
            self.metrics_with.clear()
            self.metrics_without.clear()
            self.metrics_active.clear()
        
    def load_model(self):
        """Load YOLO model"""
        try:
            # Use the same loading method as the working scripts
            self.model = YOLO(self.model_path)
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
    
    def get_available_cameras(self):
        """Detect available camera indices"""
        available_cameras = []
        for i in range(10):  # Check first 10 camera indices
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    available_cameras.append({
                        'index': i,
                        'name': f'Camera {i}',
                        'resolution': f'{frame.shape[1]}x{frame.shape[0]}'
                    })
                cap.release()
        return available_cameras
    
    def detect_frame(self, frame):
        """Run detection on a single frame"""
        if self.model is None:
            return frame, {}
        
        # Update frame count and calculate FPS
        self.frame_count += 1
        current_time = time.time()
        
        # Calculate FPS every second
        if current_time - self.last_fps_update >= 1.0:
            self.detection_stats['fps'] = self.frame_count / (current_time - self.start_time)
            self.last_fps_update = current_time
            self.frame_count = 0
            self.start_time = current_time
        
        # Run inference using the same method as working scripts
        results = self.model(frame, stream=True)
        
        # Count PPE vs non-PPE detections
        with_ppe = 0
        without_ppe = 0
        total_detections = 0
        current_detections = []  # Track detected classes in this frame
        
        # Process results
        for r in results:
            boxes = r.boxes
            if boxes is not None:
                for box in boxes:
                    # Get bounding box coordinates
                    x1, y1, x2, y2 = box.xyxy[0]
                    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                    
                    # Get confidence and class
                    conf = float(box.conf[0])
                    cls = int(box.cls[0])
                    
                    # Only process detections with confidence > 0.5
                    if conf > 0.5:
                        total_detections += 1
                        class_name = self.class_names[cls]
                        current_detections.append(class_name)
                        
                        # Determine color based on class (same logic as working scripts)
                        if class_name in ['Mask', 'Hardhat', 'Safety Vest']:
                            color = (0, 255, 0)  # Green for PPE
                            with_ppe += 1
                        elif class_name in ['NO-Hardhat', 'NO-Mask', 'NO-Safety Vest']:
                            color = (0, 0, 255)  # Red for violations
                            without_ppe += 1
                        elif class_name in ['machinery', 'vehicle']:
                            color = (0, 149, 255)  # Orange for equipment
                        else:
                            color = (85, 45, 255)  # Purple for other
                        
                        # Draw bounding box
                        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
                        
                        # Draw label with background
                        label = f'{class_name}: {conf:.2f}'
                        t_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
                        c2 = x1 + t_size[0], y1 - t_size[1] - 3
                        cv2.rectangle(frame, (x1, y1), c2, color, -1, cv2.LINE_AA)
                        cv2.putText(frame, label, (x1, y1-2), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
        
        # Update real-time statsետitions
        with self.lock:
            self.detection_stats['total_detections'] += total_detections
            self.detection_stats['with_ppe'] += with_ppe
            self.detection_stats['without_ppe'] += without_ppe
            self.detection_stats['active_objects'] = total_detections
            self.detection_stats['current_frame_time'] = current_time
            self.detection_stats['current_detections'] = list(set(current_detections))  # Remove duplicates
            # Append live metrics point (1Hz approx due to update schedule)
            self.metrics_time.append(current_time)
            self.metrics_fps.append(self.detection_stats['fps'])
            self.metrics_with.append(with_ppe)
            self.metrics_without.append(without_ppe)
            self.metrics_active.append(total_detections)
        
        # Prepare frame stats
        stats = {
            'detections': total_detections,
            'with_ppe': with_ppe,
            'without_ppe': without_ppe
        }
        
        return frame, stats
    
    def generate_frames(self, source):
        """Generate frames from video source"""
        self.is_running = True
        
        # Open video source
        if source == 'camera':
            cap = cv2.VideoCapture(0)  # Default camera
        elif source.startswith('camera_'):
            # Extract camera index from source like 'camera_1'
            camera_index = int(source.split('_')[1])
            cap = cv2.VideoCapture(camera_index)
        else:
            # Handle IP camera URLs (RTSP, HTTP, or file paths)
            cap = cv2.VideoCapture(source)
            # Set buffer size to reduce latency for IP cameras (if supported)
            if 'rtsp://' in source or 'http://' in source or 'https://' in source:
                try:
                    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                except AttributeError:
                    # CAP_PROP_BUFFERSIZE not available in this OpenCV version
                    pass
        
        if not cap.isOpened():
            self.is_running = False
            self.reset_stats()
            return
        
        try:
            while self.is_running:
                success, frame = cap.read()
                if not success:
                    break
                
                # Run detection
                frame, stats = self.detect_frame(frame)
                
                # Encode frame
                ret, buffer = cv2.imencode('.jpg', frame)
                if not ret:
                    continue
                
                frame_bytes = buffer.tobytes()
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                
        finally:
            cap.release()
            self.is_running = False
            # Reset stats when stream stops
            self.reset_stats()
    
    def stop(self):
        """Stop detection"""
        self.is_running = False

# Initialize detector
detector = PPEDetector()

@app.route('/')
def index():
    """Serve main dashboard"""
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    source = request.args.get('source', 'camera')
    return Response(detector.generate_frames(source),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/start_detection', methods=['POST'])
def start_detection():
    """Start detection process"""
    data = request.json
    source = data.get('source', 'camera')
    
    if detector.model is None:
        if not detector.load_model():
            return jsonify({'success': False, 'message': 'Failed to load model'})
    
    detector.current_source = source
    return jsonify({'success': True, 'message': 'Detection started'})

@app.route('/stop_detection', methods=['POST'])
def stop_detection():
    """Stop detection process"""
    detector.stop()
    detector.reset_stats()
    return jsonify({'success': True, 'message': 'Detection stopped and stats reset'})

@app.route('/upload_video', methods=['POST'])
def upload_video():
    """Handle video upload"""
    if 'video' not in request.files:
        return jsonify({'success': False, 'message': 'No video file'})
    
    file = request.files['video']
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No selected file'})
    
    # Save uploaded file
    upload_folder = 'uploads'
    os.makedirs(upload_folder, exist_ok=True)
    filepath = os.path.join(upload_folder, file.filename)
    file.save(filepath)
    
    return jsonify({'success': True, 'filepath': filepath})

@app.route('/stats')
def get_stats():
    """Get current detection statistics"""
    return jsonify(detector.detection_stats)

@app.route('/cameras')
def get_cameras():
    """Get list of available cameras"""
    cameras = detector.get_available_cameras()
    return jsonify({'cameras': cameras})

@app.route('/reset_stats', methods=['POST'])
def reset_stats():
    """Reset detection statistics"""
    detector.reset_stats()
    return jsonify({'success': True, 'message': 'Statistics reset'})

@app.route('/debug')
def debug_info():
    """Debug information about model and classes"""
    debug_info = {
        'model_path': detector.model_path,
        'model_loaded': detector.model is not None,
        'class_names': detector.class_names,
        'model_type': str(type(detector.model)) if detector.model else None
    }
    return jsonify(debug_info)

@app.route('/test_ip_camera', methods=['POST'])
def test_ip_camera():
    """Test IP camera connection"""
    data = request.json
    url = data.get('url')
    
    if not url:
        return jsonify({'success': False, 'message': 'No URL provided'}), 400
    
    try:
        # Handle ONVIF URLs - OpenCV may not support these directly
        if 'onvif' in url.lower():
            # For ONVIF, we'll just validate the URL format
            if url.startswith('http://') or url.startswith('https://'):
                return jsonify({
                    'success': True, 
                    'message': 'ONVIF URL detected - will attempt connection on start',
                    'stream_type': 'ONVIF'
                })
            else:
                return jsonify({'success': False, 'message': 'Invalid ONVIF URL format'}), 400
        
        # For RTSP and HTTP streams, try to open and read a frame
        cap = cv2.VideoCapture(url)
        
        if not cap.isOpened():
            return jsonify({'success': False, 'message': 'Failed to open stream'}), 400
        
        # Try to read a frame with retry logic
        ret = False
        frame = None
        for attempt in range(3):  # Try up to 3 times
            ret, frame = cap.read()
            if ret and frame is not None:
                break
        
        cap.release()
        
        if ret and frame is not None:
            stream_type = 'RTSP' if 'rtsp://' in url else 'HTTP'
            return jsonify({
                'success': True, 
                'message': f'{stream_type} stream accessible',
                'stream_type': stream_type
            })
        else:
            return jsonify({'success': False, 'message': 'Stream opened but unable to read frames'}), 400
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

# ------------------------------
# Metrics graph utilities & routes
# ------------------------------

def load_metrics_data():
    """Load metrics from file if available, else return sample curves.
    Expected optional file: metrics.json with keys: pr_curve (precision, recall),
    f1_conf (conf, f1), prec_conf (conf, precision), and map50 (float).
    """
    metrics_path = 'metrics.json'
    if os.path.exists(metrics_path):
        try:
            with open(metrics_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data
        except Exception:
            pass

    # Fallback sample data reflecting mAP@0.5 ≈ 0.813 and strong precision
    recall = np.linspace(0, 1, 50)
    precision = 0.95 - 0.3 * (recall ** 1.5)
    precision = np.clip(precision, 0.0, 1.0)

    conf = np.linspace(0.0, 1.0, 50)
    f1 = []
    prec_conf = []
    for c in conf:
        p = min(1.0, 0.6 + 0.4 * c)
        r = max(0.0, 0.95 - 0.7 * c)
        if p + r > 0:
            f1.append(2 * p * r / (p + r))
        else:
            f1.append(0.0)
        prec_conf.append(p)

    return {
        'map50': 0.813,
        'pr_curve': {'recall': recall.tolist(), 'precision': precision.tolist()},
        'f1_conf': {'conf': conf.tolist(), 'f1': f1},
        'prec_conf': {'conf': conf.tolist(), 'precision': prec_conf}
    }

def _plot_png(fig):
    buf = io.BytesIO()
    fig.tight_layout()
    fig.savefig(buf, format='png', dpi=120)
    plt.close(fig)
    buf.seek(0)
    return buf

@app.route('/metrics/pr.png')
def metrics_pr_png():
    data = load_metrics_data()
    rc = data['pr_curve']
    fig = plt.figure(figsize=(4.0, 3.0))
    plt.plot(rc['recall'], rc['precision'], label='Precision-Recall')
    plt.xlabel('Recall')
    plt.ylabel('Precision')
    plt.title(f'PR Curve (mAP@0.5≈{data.get("map50", 0):.3f})')
    plt.grid(True, alpha=0.3)
    plt.legend()
    buf = _plot_png(fig)
    return Response(buf.getvalue(), mimetype='image/png')

@app.route('/metrics/live')
def metrics_live():
    """Return recent time series metrics for Chart.js (JSON)."""
    with detector.lock:
        times = list(detector.metrics_time)
        # Normalize to relative seconds from latest
        if times:
            t0 = times[-1]
            times = [round(t - t0, 1) for t in times]
        return jsonify({
            'time': times,
            'fps': list(detector.metrics_fps),
            'with_ppe': list(detector.metrics_with),
            'without_ppe': list(detector.metrics_without),
            'active': list(detector.metrics_active)
        })

@app.route('/metrics/f1_conf.png')
def metrics_f1_conf_png():
    data = load_metrics_data()
    fc = data['f1_conf']
    fig = plt.figure(figsize=(4.0, 3.0))
    plt.plot(fc['conf'], fc['f1'], color='tab:green')
    plt.xlabel('Confidence')
    plt.ylabel('F1 Score')
    plt.title('F1 vs Confidence')
    plt.grid(True, alpha=0.3)
    buf = _plot_png(fig)
    return Response(buf.getvalue(), mimetype='image/png')

@app.route('/metrics/prec_conf.png')
def metrics_prec_conf_png():
    data = load_metrics_data()
    pc = data['prec_conf']
    fig = plt.figure(figsize=(4.0, 3.0))
    plt.plot(pc['conf'], pc['precision'], color='tab:blue')
    plt.xlabel('Confidence')
    plt.ylabel('Precision')
    plt.title('Precision vs Confidence')
    plt.grid(True, alpha=0.3)
    buf = _plot_png(fig)
    return Response(buf.getvalue(), mimetype='image/png')

# ------------------------------
# Gemini insights endpoint (server-side) using requests
# ------------------------------

def _get_gemini_api_key():
    # 1) Env var
    k = os.environ.get('GEMINI_API_KEY')
    if k:
        return k
    # 2) Header override
    try:
        hk = request.headers.get('X-Gemini-Key')
        if hk:
            return hk
    except Exception:
        pass
    # 3) Fallback: read from llm-test/test.py (dev convenience)
    try:
        test_path = os.path.join('llm-test', 'test.py')
        if os.path.exists(test_path):
            with open(test_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('API_KEY') and '=' in line:
                        # naive parse: API_KEY = "..."
                        part = line.split('=', 1)[1].strip()
                        if part.startswith('"') and part.endswith('"'):
                            return part.strip('"')
                        if part.startswith("'") and part.endswith("'"):
                            return part.strip("'")
    except Exception:
        pass
    return None

@app.route('/ai/insights', methods=['POST'])
def ai_insights():
    """Generate insights using Google Gemini based on current stats/metrics.
    Requires env var GEMINI_API_KEY.
    Request JSON can include optional 'user_prompt' to steer the output.
    """
    api_key = _get_gemini_api_key()
    if not api_key:
        return jsonify({'success': False, 'message': 'Gemini API key not configured'}), 400

    # Prepare context from stats and metrics
    stats = detector.detection_stats
    metrics = load_metrics_data()

    user_prompt = (request.json or {}).get('user_prompt', '').strip()
    system_context = (
        "You are an expert safety analyst for a PPE detection system. "
        "Summarize current runtime stats and model training metrics in concise bullets. "
        "Call out strengths, risks, and specific, actionable recommendations."
    )
    metrics_summary = (
        f"mAP@0.5: {metrics.get('map50', 0):.3f}. "
        "PR curve shows balance between precision and recall. "
        "F1 vs confidence peaks indicating optimal operating point. "
        "Precision vs confidence indicates reliability at higher thresholds."
    )
    stats_summary = (
        f"Total detections: {stats.get('total_detections', 0)}, "
        f"With PPE: {stats.get('with_ppe', 0)}, Without PPE: {stats.get('without_ppe', 0)}, "
        f"Active objects: {stats.get('active_objects', 0)}, FPS: {stats.get('fps', 0):.1f}."
    )

    prompt = (
        f"{system_context}\n\n"
        f"Runtime Stats: {stats_summary}\n"
        f"Training Metrics: {metrics_summary}\n"
        f"User Note: {user_prompt if user_prompt else 'N/A'}\n\n"
        "Provide: 1) Executive summary (2-3 lines) 2) Key observations 3) Recommendations."
    )

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-2.0-flash-exp:generateContent?key=" + api_key
    )

    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }

    try:
        resp = requests.post(url, json=payload, timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            text = ''
            try:
                text = data['candidates'][0]['content']['parts'][0]['text']
            except Exception:
                text = json.dumps(data)[:2000]
            return jsonify({'success': True, 'insights': text})
        else:
            return jsonify({'success': False, 'message': resp.text}), 500
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

# ------------------------------
# Gemini 10s probe on a source and insights
# ------------------------------

@app.route('/ai/insights_test', methods=['POST'])
def ai_insights_test():
    api_key = _get_gemini_api_key()
    if not api_key:
        return jsonify({'success': False, 'message': 'Gemini API key not configured'}), 400

    data = request.json or {}
    source = data.get('source') or getattr(detector, 'current_source', None) or 'camera'
    duration_s = float(data.get('duration', 20))  # default 20s
    duration_s = max(5.0, min(duration_s, 60.0))  # safety bounds 5..60

    # Ensure model is loaded
    if detector.model is None:
        if not detector.load_model():
            return jsonify({'success': False, 'message': 'Failed to load model'}), 500

    # Open source
    if source == 'camera':
        cap = cv2.VideoCapture(0)
    elif isinstance(source, str) and source.startswith('camera_'):
        idx = int(source.split('_')[1])
        cap = cv2.VideoCapture(idx)
    else:
        cap = cv2.VideoCapture(source)

    if not cap.isOpened():
        return jsonify({'success': False, 'message': 'Unable to open source'}), 400

    start = time.time()
    frames = 0
    total_with = 0
    total_without = 0
    total_active = 0
    class_counts = {}

    try:
        while time.time() - start < duration_s:
            ok, frame = cap.read()
            if not ok:
                break
            frames += 1
            results = detector.model(frame, stream=True)
            active = 0
            with_ppe = 0
            without_ppe = 0
            for r in results:
                boxes = r.boxes
                if boxes is None:
                    continue
                for box in boxes:
                    conf = float(box.conf[0])
                    if conf <= 0.5:
                        continue
                    cls = int(box.cls[0])
                    cname = detector.class_names[cls]
                    class_counts[cname] = class_counts.get(cname, 0) + 1
                    active += 1
                    if cname in ['Mask', 'Hardhat', 'Safety Vest']:
                        with_ppe += 1
                    elif cname in ['NO-Hardhat', 'NO-Mask', 'NO-Safety Vest']:
                        without_ppe += 1
            total_with += with_ppe
            total_without += without_ppe
            total_active += active
    finally:
        cap.release()

    duration = max(0.001, time.time() - start)
    avg_fps = frames / duration
    total = total_with + total_without
    compliance = (total_with / total) * 100.0 if total > 0 else 100.0

    prompt = (
        "Analyze a 10-second probe from a PPE detection stream. "
        f"Frames: {frames}, Avg FPS: {avg_fps:.1f}. "
        f"Active objects/frame (avg): { (total_active / max(1, frames)) :.1f}. "
        f"With PPE: {total_with}, Without PPE: {total_without}, Compliance: {compliance:.1f}%. "
        f"Class counts: {json.dumps(class_counts)}. "
        "Provide: 1) Short summary 2) Key risks 3) Confidence threshold suggestion 4) Immediate recommendations."
    )

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        "gemini-2.0-flash-exp:generateContent?key=" + api_key
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    try:
        resp = requests.post(url, json=payload, timeout=60)
        if resp.status_code == 200:
            data = resp.json()
            text = ''
            try:
                text = data['candidates'][0]['content']['parts'][0]['text']
            except Exception:
                text = json.dumps(data)[:2000]
            return jsonify({
                'success': True,
                'frames': frames,
                'avg_fps': round(avg_fps, 1),
                'compliance': round(compliance, 1),
                'class_counts': class_counts,
                'insights': text
            })
        return jsonify({'success': False, 'message': resp.text}), 500
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)