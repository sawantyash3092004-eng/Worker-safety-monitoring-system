# SafeVision - Worker Safety Monitoring System

![SafeVision Logo](static/images/logo.png)

A comprehensive **Worker Safety Monitoring System** using **Machine Vision and Sensor Fusion** powered by YOLO object detection. This system provides real-time PPE (Personal Protective Equipment) detection and monitoring for construction sites, industrial facilities, and hazardous work environments.

## Overview

SafeVision is an intelligent safety monitoring system that uses advanced computer vision to detect and monitor Personal Protective Equipment compliance in real-time. The system can identify workers wearing or missing essential safety equipment and provide instant alerts and statistics.

### Key Features

- **Real-time Camera Detection** - Multiple camera support with automatic detection
- **Video File Processing** - Upload and analyze pre-recorded videos
- **Built-in Demo Videos** - Test with included PPE demonstration videos
- **Live Statistics Dashboard** - Real-time FPS, detection counts, and safety scores
- **Camera Management** - Auto-detect and switch between available cameras
- **Safety Scoring** - Color-coded safety compliance percentage
- **Modern Web Interface** - Responsive, professional dashboard
- **High Performance** - Optimized YOLO model for real-time processing

## Detected Safety Equipment

The system can detect the following PPE classes:

| **Safety Equipment** | **Violation Detection** | **Color Code** |
|---------------------|------------------------|----------------|
| Hardhat | NO-Hardhat | Green / Red |
| Safety Vest | NO-Safety Vest | Green / Red |
| Mask | NO-Mask | Green / Red |
| Safety Cone | - | Orange |
| Machinery | - | Orange |
| Vehicle | - | Orange |
| Person | - | Purple |

## Quick Start

### Prerequisites

- Python 3.8+
- Webcam or video files
- Modern web browser

### Installation

#### Option 1: Automated Installation (Recommended)

**For Windows:**
1. **Clone the repository**
   ```bash
   git clone https://github.com/Vinayakmane47/PPE_detection_YOLO.git
   cd PPE_detection_YOLO
   ```

2. **Run the installation script**
   ```bash
   install_safevision.bat
   ```

3. **Start the application**
   ```bash
   run_safevision.bat
   ```

**For Linux/Mac:**
1. **Clone the repository**
   ```bash
   git clone https://github.com/Vinayakmane47/PPE_detection_YOLO.git
   cd PPE_detection_YOLO
   ```

2. **Make scripts executable and run installation**
   ```bash
   chmod +x install_safevision.sh run_safevision.sh
   ./install_safevision.sh
   ```

3. **Start the application**
   ```bash
   ./run_safevision.sh
   ```

#### Option 2: Manual Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Vinayakmane47/PPE_detection_YOLO.git
   cd PPE_detection_YOLO
   ```

2. **Create virtual environment**
   ```bash
   python -m venv safevision_env
   ```

3. **Activate virtual environment**
   ```bash
   # Windows
   safevision_env\Scripts\activate
   
   # Linux/Mac
   source safevision_env/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**
   ```bash
   python app.py
   ```

6. **Access the dashboard**
   - Open your browser and go to: `http://localhost:5000`
   - The SafeVision dashboard will load automatically

## How to Use

### 1. Camera Mode
- **Purpose**: Real-time detection from connected cameras
- **Features**: 
  - Auto-detect available cameras
  - Switch between multiple cameras
  - Live video feed with detection overlays
- **Steps**:
  1. Select "Camera" mode
  2. Choose your camera from the dropdown
  3. Click "Start Detection"

### 2. Video Mode
- **Purpose**: Analyze pre-recorded video files
- **Features**:
  - Built-in demo videos (PPE Demo 1, 2, 3)
  - Process any MP4 video file
  - Frame-by-frame analysis
- **Steps**:
  1. Select "Video" mode
  2. Choose a demo video or upload your own
  3. Click "Start Detection"

### 3. Upload Mode
- **Purpose**: Upload and analyze custom video files
- **Features**:
  - Support for MP4, AVI, MOV formats
  - Drag-and-drop interface
  - Temporary file storage
- **Steps**:
  1. Select "Upload" mode
  2. Click the upload area or drag files
  3. Wait for upload completion
  4. Click "Start Detection"

## Dashboard Features

### Real-time Statistics
- **Total Detections**: Cumulative count of all detected objects
- **Current FPS**: Real-time processing speed
- **Active Objects**: Number of objects in current frame
- **With PPE**: Count of properly equipped workers
- **Without PPE**: Count of safety violations
- **Safety Score**: Percentage-based safety compliance (color-coded)

### Safety Score Color Coding
- **Green (80%+)**: Excellent safety compliance
- **Yellow (60-79%)**: Warning - needs attention
- **Red (<60%)**: Critical - immediate action required

## Technical Specifications

### Model Details
- **Framework**: YOLOv5 (Ultralytics)
- **Model File**: `YOLO-Weights/ppe.pt`
- **Input Resolution**: 640x640 pixels
- **Confidence Threshold**: 0.5
- **Classes**: 10 PPE-related classes

### System Requirements
- **CPU**: Multi-core processor (Intel i5+ recommended)
- **RAM**: 8GB+ recommended
- **GPU**: CUDA-compatible GPU (optional, for faster processing)
- **Storage**: 2GB+ free space
- **Camera**: USB webcam or IP camera

### Performance
- **Real-time Processing**: 25-30 FPS on modern hardware
- **Detection Accuracy**: 90%+ on trained classes
- **Latency**: <100ms processing delay
- **Memory Usage**: ~2GB RAM during operation

## API Endpoints

The system provides REST API endpoints for integration:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main dashboard |
| `/video_feed` | GET | Live video stream |
| `/start_detection` | POST | Start detection process |
| `/stop_detection` | POST | Stop detection process |
| `/upload_video` | POST | Upload video file |
| `/stats` | GET | Get current statistics |
| `/cameras` | GET | List available cameras |
| `/reset_stats` | POST | Reset statistics |
| `/debug` | GET | Debug information |

## Project Structure

```
SafeVision-Worker-Safety-Monitoring-System/
├── app.py                          # Main Flask application
├── main.py                         # Standalone detection script
├── YOLO_Video.py                   # Video processing utilities
├── requirements.txt                 # Python dependencies
├── README.md                       # This documentation
├── YOLO-Weights/
│   └── ppe.pt                      # Trained YOLO model
├── Videos/                         # Demo video files
│   ├── ppe-1.mp4
│   ├── ppe-2.mp4
│   └── ppe-3.mp4
├── templates/
│   └── index.html                  # Web dashboard template
├── static/
│   ├── images/                     # UI assets
│   └── files/                      # Additional resources
└── uploads/                        # Temporary upload storage
```

## What We Added in This Release

- Real-time dashboard improvements:
  - Camera selection and upload/video modes
  - Auto-reset stats on stop/not playing
  - Live Chart.js graphs (PR, F1, Precision) with periodic refresh
- Metrics data service:
  - JSON endpoint `/metrics/live` for time-series (fps, with_ppe, without_ppe, active)
  - Static training curves also available via PNG endpoints
- LLM integration (Gemini):
  - `POST /ai/insights` for on-demand narrative insights from current stats/metrics
  - `POST /ai/insights_test` to run a short probe (default 20s) on current source and generate insights
  - Dashboard “Run 20s Probe” button with live countdown and insights panel

## LLM (Gemini) – What It Does

The LLM augments the system with human-readable analysis and recommendations. It can:

- Summarize session status: compliance, activity, average FPS, top detections
- Flag risks and likely causes (low FPS, camera angle/lighting, dominant violations)
- Recommend confidence thresholds (precision vs recall trade-off)
- Propose immediate actions (policy reinforcement, camera tuning, data collection for retraining)
- Generate shift/site reports and SOP-style checklists
- Answer natural language prompts about the metrics and detections

### How the 20s Probe Works

1. Collects ~20 seconds of detections from the selected source (camera/upload/video)
2. Aggregates frames, avg FPS, average active objects, class counts, and PPE compliance percentage
3. Sends a compact prompt to Gemini and returns a structured narrative for operators

Example probe insight (from a 20s test):

Frames: 6, Avg FPS: 0.3, Compliance: 60%
Classes: {"Hardhat":6, "NO-Mask":6, "NO-Safety Vest":2, "Person":6, "Safety Vest":6}

Short Summary:
The probe shows low frame rate and ~4–5 objects/frame. Compliance at 60% indicates risks; vests and hardhats appear, but NO‑Safety Vest occurs.

Key Risks:
- Very low FPS can miss fast events
- Safety vest non-compliance
- Overall low compliance (potential systemic issue)

Confidence Threshold Suggestion:
- Start conservative (e.g., 0.75–0.8) for fewer false positives; iterate using logged detections

Immediate Recommendations:
- Improve FPS (hardware/codec/camera settings)
- Review NO‑Safety Vest frames (verify true vs false detections)
- Reinforce safety vest policy; gather data and retrain if needed
- Track precision/recall per class; continuous monitoring and alerts

### Enabling Gemini

- Provide the API key by one of the following (in order of precedence):
  - Env var `GEMINI_API_KEY`
  - Request header `X-Gemini-Key`
  - Dev convenience: `llm-test/test.py` file containing `API_KEY = "..."`

### Endpoints for LLM and Charts

- `POST /ai/insights` – on-demand insights from current stats and training metrics
  - Body: `{ "user_prompt": "optional extra instruction" }`
- `POST /ai/insights_test` – run a probe and generate insights
  - Body: `{ "source": "camera_0" | "Videos/ppe-1.mp4" | "uploads/...", "duration": 20 }`
- `GET /metrics/live` – live time-series JSON for charts (`time`, `fps`, `with_ppe`, `without_ppe`, `active`)

## Use Cases

### Construction Sites
- Monitor hard hat compliance
- Detect safety vest usage
- Track worker safety in real-time
- Generate safety reports

### Industrial Facilities
- Ensure PPE compliance in hazardous areas
- Monitor machinery safety zones
- Track vehicle movement in restricted areas
- Automated safety alerts

### Manufacturing Plants
- Monitor mask usage in clean rooms
- Detect safety violations
- Track equipment usage
- Generate compliance reports

## Troubleshooting

### Common Issues

**Camera not detected:**
- Check camera permissions
- Try different USB ports
- Click "🔄 Refresh" button
- Restart the application

**Video not playing:**
- Ensure video format is MP4
- Check file path permissions
- Try different video file
- Check browser compatibility

**Low detection accuracy:**
- Ensure good lighting conditions
- Check camera positioning
- Verify model file exists
- Adjust confidence threshold

**Performance issues:**
- Close other applications
- Use GPU acceleration if available
- Reduce video resolution
- Check system resources

### Debug Mode
Visit `http://localhost:5000/debug` to check:
- Model loading status
- Available class names
- System configuration

## Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- **YOLOv5 Team** - For the excellent object detection framework
- **Ultralytics** - For maintaining and improving YOLO
- **Roboflow** - For providing the PPE detection dataset
- **OpenCV Community** - For computer vision tools
- **Flask Team** - For the web framework

## Support

For support, questions, or feature requests:
- Email: [your-email@domain.com]
- Issues: [GitHub Issues](https://github.com/Vinayakmane47/PPE_detection_YOLO/issues)
- Discussions: [GitHub Discussions](https://github.com/Vinayakmane47/PPE_detection_YOLO/discussions)

## Future Enhancements

- [ ] **Mobile App Integration** - iOS/Android companion apps
- [ ] **Cloud Deployment** - AWS/Azure cloud hosting
- [ ] **Multi-language Support** - Internationalization
- [ ] **Advanced Analytics** - Machine learning insights
- [ ] **IoT Integration** - Sensor fusion capabilities
- [ ] **Alert System** - Email/SMS notifications
- [ ] **Report Generation** - Automated safety reports
- [ ] **User Management** - Multi-user access control

---

**SafeVision** - *Protecting Workers Through Intelligent Vision*

*Built with love for workplace safety*# worker-safety-Monitoring-System
