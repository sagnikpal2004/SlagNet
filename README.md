# SlagNet

A computer vision system for measuring the width of molten slag or bright objects in industrial images. SlagNet automatically detects the brightest regions in an image and calculates their median width, providing accurate real-world measurements through camera calibration.

## 🎯 What It Measures

SlagNet analyzes each horizontal row of an image to find the brightest pixels (typically molten slag or heated material), then calculates:

- **Median width** of the bright zone across all rows
- **Average width** and width statistics  
- **Total pixels** in the bright region
- **Real-world measurements** in millimeters (with calibration)

The system uses the **median width** as the primary measurement because it's robust against outliers and represents the most consistent width of the central bright feature.

## 🚀 Quick Start

### 1. Setup

```bash
# Clone the repository
cd SlagNet

# Install dependencies
pip install opencv-python numpy matplotlib

# Your project structure should look like:
# SlagNet/
# ├── dataset/
# │   └── img1.png           # Your slag image
# └── src/
#     ├── main.py            # Main analysis script
#     └── calibration.py     # Calibration tool
```

### 2. Calibrate the Camera

**This step is crucial for accurate measurements!**

```bash
cd src
python calibration.py
```

**Calibration Process:**
1. Choose option `1` (Manual calibration)
2. Provide path to a calibration image containing a reference object with known dimensions
3. **Click two points** on the reference object (e.g., marks on a ruler 10mm apart)
4. Enter the **real-world distance** between those points (e.g., `10`)
5. Enter the **distance from camera** to the calibration object (e.g., `500`)

The calibration is automatically saved to `dataset/calibration.json`.

**💡 Calibration Tips:**
- Use a ruler, coin, or any object with known dimensions
- Place the reference object in the same plane as your slag measurements
- The more precise your reference measurement, the more accurate your results
- If the slag is at a different distance from the camera than your calibration object, the system will automatically correct for this

### 3. Analyze Slag Images

```bash
python main.py
```

The system will:
1. Load your calibration automatically
2. Ask for the **distance from camera to slag** (for distance correction if needed)
3. Analyze the image and show results
4. Display 4 visualizations:
   - Original image
   - Brightest pixels mask
   - Width measurements graph
   - Width measurements overlay

## 📊 Understanding the Results

### Console Output
```
==================================================
BRIGHTNESS ANALYSIS RESULTS
==================================================
Image dimensions: 1379x916 pixels
Maximum brightness: 255
Brightness threshold: 242.2
Total brightest pixels: 15224

WIDTH MEASUREMENTS:
Average width: 242.3 pixels
Typical width (median): 242.3 pixels    ← PRIMARY MEASUREMENT
Maximum width: 792 pixels
Minimum width: 4 pixels

WIDTH MEASUREMENTS (METRIC):
Average width: 1211.50 mm
Typical width (median): 1211.50 mm      ← REAL-WORLD MEASUREMENT
Maximum width: 3960.00 mm
Minimum width: 20.00 mm
```

### Key Measurements

- **Typical width (median)**: The most representative width of your slag stream
- **Real-world measurements**: Converted to millimeters using your calibration
- **Width statistics**: Shows consistency (small difference between min/max = consistent width)

### Visual Outputs

1. **Original Image**: Your input image
2. **Brightest Pixels Mask**: Shows which pixels are considered "bright" (slag)
3. **Width vs Height Graph**: Shows how slag width varies vertically
4. **Width Overlay**: Black image showing exactly what regions were measured

## ⚙️ How It Works

### Brightness Detection
- Finds the maximum brightness in the image
- Sets threshold at 95% of maximum brightness
- Identifies all pixels above this threshold as "slag"

### Width Measurement  
- Analyzes each horizontal row of the image
- Finds leftmost and rightmost bright pixels in each row
- Calculates width as: `right_bound - left_bound + 1`
- Uses **median** of all row widths as final measurement (robust against outliers)

### Distance Correction
The system accounts for perspective effects:
- Objects closer to camera appear larger (more pixels/mm)
- Objects farther from camera appear smaller (fewer pixels/mm)
- Automatically corrects calibration based on distance differences

Formula: `corrected_calibration = original_calibration × (target_distance / reference_distance)`

## 📁 Project Structure

```
SlagNet/
├── README.md
├── requirements.txt
├── dataset/
│   ├── img1.png              # Your slag images
│   └── calibration.json      # Calibration data (auto-generated)
└── src/
    ├── main.py               # Main analysis script
    └── calibration.py        # Calibration tool
```

## 🔧 Configuration

### Brightness Threshold
In `main.py`, line ~38:
```python
brightness_threshold = max_brightness * 0.95  # Adjust from 0.95 if needed
```
- Increase (e.g., 0.98) for stricter bright pixel detection
- Decrease (e.g., 0.90) for more inclusive detection

### Image Path
In `main.py`, line ~193:
```python
image_path = Path("./dataset/img1.png")  # Change to your image
```

## 🚀 Future Development

### Video Analysis
The next major feature will be **video processing** to analyze slag width over time:

- Process video frame-by-frame
- Generate time-series graphs of slag width
- Identify trends and patterns in slag behavior
- Export data for further analysis

**Planned capabilities:**
- Real-time slag width monitoring
- Automated alerts for unusual width variations
- Statistical analysis of slag stability over time
- Integration with industrial control systems

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with your own slag images
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Need help?** Open an issue with your calibration setup and sample images.