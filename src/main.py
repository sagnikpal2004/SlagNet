import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import json

def load_calibration(filename="calibration.json"):
    """Load calibration value from file"""
    try:
        with open(filename, 'r') as f:
            calibration_data = json.load(f)
        
        calibration = calibration_data["calibration_m_per_pixel"]
        distance = calibration_data.get("reference_distance_mm", None)
        
        return calibration, distance
    except FileNotFoundError:
        print(f"Calibration file {filename} not found. Using manual calibration value.")
        return None, None

def calculate_distance_corrected_calibration(original_calibration, original_distance, target_distance):
    """
    Calculate corrected calibration for objects at different distances.
    
    Args:
        original_calibration (float): Calibration at the reference distance (m/pixel)
        original_distance (float): Distance where calibration was measured (mm)
        target_distance (float): Distance where measurements will be taken (mm)
    
    Returns:
        float: Corrected calibration factor (m/pixel)
    """
    if original_distance is None:
        print("Warning: No reference distance found in calibration file.")
        print("Distance correction cannot be applied.")
        return original_calibration
    
    if target_distance == original_distance:
        print(f"Target distance matches reference distance ({original_distance}mm). No correction needed.")
        return original_calibration
    
    # The calibration scales linearly with distance
    corrected_calibration = original_calibration * (target_distance / original_distance)
    
    print(f"Distance correction applied:")
    print(f"  Original calibration at {original_distance}mm: {original_calibration:.8f} m/pixel")
    print(f"  Corrected calibration at {target_distance}mm: {corrected_calibration:.8f} m/pixel")
    print(f"  Correction factor: {target_distance / original_distance:.4f}")
    
    return corrected_calibration

def load_and_analyze_image(image_path, calibration_m_per_pixel=None):
    """
    Load an image and analyze the brightest pixels to find the width of the central bright zone.
    
    Args:
        image_path (str): Path to the image file
        calibration_m_per_pixel (float): Calibration factor - meters per pixel (optional)
    
    Returns:
        dict: Analysis results including width measurements and pixel counts
    """
    # Load the image
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Could not load image from {image_path}")
    
    # Convert to grayscale for brightness analysis
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    print(f"Image dimensions: {gray.shape[1]}x{gray.shape[0]} pixels")
    
    # Find the maximum brightness value
    max_brightness = np.max(gray)
    print(f"Maximum brightness value: {max_brightness}")
    
    # Define threshold for "brightest" pixels (e.g., top 5% of brightness)
    brightness_threshold = max_brightness * 0.95
    print(f"Brightness threshold (95% of max): {brightness_threshold}")
    
    # Create mask for brightest pixels
    brightest_mask = gray >= brightness_threshold
    
    # Find all brightest pixel coordinates
    brightest_coords = np.where(brightest_mask)
    brightest_pixels = list(zip(brightest_coords[1], brightest_coords[0]))  # (x, y) format
    
    print(f"Number of brightest pixels: {len(brightest_pixels)}")
    
    if len(brightest_pixels) == 0:
        return {"error": "No brightest pixels found"}
    
    # Analyze the central vertical line
    image_height, image_width = gray.shape
    center_x = image_width // 2
    
    # For each row, find the extent of bright pixels around the center
    width_measurements = []
    
    for y in range(image_height):
        # Get the row of pixels
        row = gray[y, :]
        
        # Find bright pixels in this row
        bright_pixels_in_row = np.where(row >= brightness_threshold)[0]
        
        if len(bright_pixels_in_row) > 0:
            # Find the leftmost and rightmost bright pixels
            left_bound = np.min(bright_pixels_in_row)
            right_bound = np.max(bright_pixels_in_row)
            width = right_bound - left_bound + 1
            
            width_measurements.append({
                'y': y,
                'left_bound': left_bound,
                'right_bound': right_bound,
                'width': width,
                'center_offset': (left_bound + right_bound) / 2 - center_x
            })
    
    if not width_measurements:
        return {"error": "No bright horizontal lines found"}
    
    # Calculate statistics
    widths = [m['width'] for m in width_measurements]
    avg_width = np.mean(widths)
    max_width = np.max(widths)
    min_width = np.min(widths)
    
    # Find the main bright zone (most common width area)
    # Focus on the central region where the bright line is most consistent
    central_measurements = [m for m in width_measurements 
                          if abs(m['center_offset']) < avg_width/2]
    
    if central_measurements:
        central_widths = [m['width'] for m in central_measurements]
        typical_width = np.median(central_widths)
        
        # Count total pixels in the central bright zone
        total_pixels_in_zone = sum(m['width'] for m in central_measurements)
        zone_height = len(central_measurements)
    else:
        typical_width = avg_width
        total_pixels_in_zone = sum(widths)
        zone_height = len(width_measurements)
    
    results = {
        'image_dimensions': (image_width, image_height),
        'max_brightness': max_brightness,
        'brightness_threshold': brightness_threshold,
        'total_brightest_pixels': len(brightest_pixels),
        'calibration_m_per_pixel': calibration_m_per_pixel,
        'width_statistics': {
            'average_width': avg_width,
            'typical_width': typical_width,
            'max_width': max_width,
            'min_width': min_width,
            # Add metric measurements if calibration is provided
            'average_width_m': avg_width * calibration_m_per_pixel if calibration_m_per_pixel else None,
            'typical_width_m': typical_width * calibration_m_per_pixel if calibration_m_per_pixel else None,
            'max_width_m': max_width * calibration_m_per_pixel if calibration_m_per_pixel else None,
            'min_width_m': min_width * calibration_m_per_pixel if calibration_m_per_pixel else None
        },
        'central_zone': {
            'height': zone_height,
            'total_pixels': total_pixels_in_zone,
            'pixels_per_row': total_pixels_in_zone / zone_height if zone_height > 0 else 0
        },
        'measurements_count': len(width_measurements)
    }
    
    return results, gray, brightest_mask, width_measurements

def visualize_analysis(gray, brightest_mask, width_measurements, results):
    """Create visualizations of the analysis"""
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Original grayscale image
    axes[0, 0].imshow(gray, cmap='gray')
    axes[0, 0].set_title('Original Grayscale Image')
    axes[0, 0].axis('off')
    
    # Brightest pixels mask
    axes[0, 1].imshow(brightest_mask, cmap='hot')
    axes[0, 1].set_title('Brightest Pixels Mask')
    axes[0, 1].axis('off')
    
    # Width measurements plot
    if width_measurements:
        y_coords = [m['y'] for m in width_measurements]
        widths = [m['width'] for m in width_measurements]
        
        axes[1, 0].plot(y_coords, widths, 'b-', linewidth=2)
        axes[1, 0].set_xlabel('Y Position (Row)')
        axes[1, 0].set_ylabel('Width (pixels)')
        axes[1, 0].set_title('Width of Bright Zone vs Height')
        axes[1, 0].grid(True)
        
        # Highlight the typical width
        typical_width = results['width_statistics']['typical_width']
        axes[1, 0].axhline(y=typical_width, color='r', linestyle='--', 
                          label=f'Typical Width: {typical_width:.1f}px')
        
        # Add metric label if calibration is available
        if results.get('calibration_m_per_pixel'):
            typical_width_m = results['width_statistics']['typical_width_m']
            axes[1, 0].axhline(y=typical_width, color='r', linestyle='--', 
                              label=f'Typical Width: {typical_width:.1f}px ({typical_width_m*1000:.2f}mm)')
        
        axes[1, 0].legend()
    
    # Overlay with width visualization
    # overlay = gray.copy()
    overlay = np.zeros_like(gray)
    for m in width_measurements:
        y = m['y']
        left = m['left_bound']
        right = m['right_bound']
        # Draw lines to show the width bounds
        overlay[y, left:right+1] = 255
    
    axes[1, 1].imshow(overlay, cmap='gray')
    axes[1, 1].set_title('Width Measurements Overlay')
    # axes[1, 1].axis('off')
    
    plt.tight_layout()
    plt.show()

def main():
    # Path to the image
    image_path = Path("./dataset/img1.png")
    
    # Try to load calibration from file, otherwise use manual value
    calibration_m_per_pixel, reference_distance = load_calibration("./dataset/calibration.json")
    
    if calibration_m_per_pixel is None:
        # Fallback to manual calibration value
        # Set this value based on your calibration measurement
        # Example: if 100 pixels = 0.05 meters, then calibration = 0.05/100 = 0.0005
        calibration_m_per_pixel = 0.005  # Set to your calibration value, e.g., 0.0005
        reference_distance = None
        print(f"Using manual calibration: {calibration_m_per_pixel:.6f} m/pixel")
    else:
        print(f"Loaded calibration from file: {calibration_m_per_pixel:.6f} m/pixel")
        if reference_distance:
            print(f"Reference distance: {reference_distance} mm")
    
    # Ask for measurement distance
    measurement_distance = None
    if reference_distance:
        try:
            measurement_distance = float(input(f"Enter distance from camera to bright objects being measured (mm) [default: {reference_distance}]: ") or reference_distance)
            
            # Apply distance correction if needed
            if measurement_distance != reference_distance:
                calibration_m_per_pixel = calculate_distance_corrected_calibration(
                    calibration_m_per_pixel, reference_distance, measurement_distance
                )
            
        except ValueError:
            print("Invalid input. Using reference distance.")
            measurement_distance = reference_distance
    else:
        print("No reference distance available. Using calibration as-is.")
    
    try:
        # Analyze the image
        results, gray, brightest_mask, width_measurements = load_and_analyze_image(str(image_path), calibration_m_per_pixel)
        
        if "error" in results:
            print(f"Error: {results['error']}")
            return
        
        # Print results
        print("\n" + "="*50)
        print("BRIGHTNESS ANALYSIS RESULTS")
        print("="*50)
        
        print(f"Image dimensions: {results['image_dimensions'][0]}x{results['image_dimensions'][1]} pixels")
        print(f"Maximum brightness: {results['max_brightness']}")
        print(f"Brightness threshold: {results['brightness_threshold']:.1f}")
        print(f"Total brightest pixels: {results['total_brightest_pixels']}")
        
        if calibration_m_per_pixel:
            print(f"Calibration: {calibration_m_per_pixel:.6f} m/pixel")
            if measurement_distance:
                print(f"Measurement distance: {measurement_distance} mm")
        
        print(f"\nWIDTH MEASUREMENTS:")
        print(f"Average width: {results['width_statistics']['average_width']:.1f} pixels")
        print(f"Typical width (median): {results['width_statistics']['typical_width']:.1f} pixels")
        print(f"Maximum width: {results['width_statistics']['max_width']} pixels")
        print(f"Minimum width: {results['width_statistics']['min_width']} pixels")
        
        # Print metric measurements if calibration is available
        if calibration_m_per_pixel:
            print(f"\nWIDTH MEASUREMENTS (METRIC):")
            print(f"Average width: {results['width_statistics']['average_width_m']*1000:.2f} mm")
            print(f"Typical width (median): {results['width_statistics']['typical_width_m']*1000:.2f} mm")
            print(f"Maximum width: {results['width_statistics']['max_width_m']*1000:.2f} mm")
            print(f"Minimum width: {results['width_statistics']['min_width_m']*1000:.2f} mm")
        
        print(f"\nCENTRAL BRIGHT ZONE:")
        print(f"Zone height: {results['central_zone']['height']} rows")
        print(f"Total pixels in zone: {results['central_zone']['total_pixels']}")
        print(f"Average pixels per row: {results['central_zone']['pixels_per_row']:.1f}")
        
        print(f"\nMeasurements taken from {results['measurements_count']} rows")
        
        # Create visualizations
        visualize_analysis(gray, brightest_mask, width_measurements, results)
        
    except Exception as e:
        print(f"Error processing image: {e}")

if __name__ == "__main__":
    main()
