import cv2
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import json

# def detect_ruler_marks(image_path, known_distance_mm, show_debug=True):
#     """
#     Detect ruler marks or regularly spaced features to calculate calibration.
#     
#     Args:
#         image_path (str): Path to calibration image with ruler/scale
#         known_distance_mm (float): Known real-world distance between marks in mm
#         show_debug (bool): Whether to show debug visualizations
#     
#     Returns:
#         float: Calibration factor in meters per pixel
#     """
#     # Load image
#     image = cv2.imread(image_path)
#     gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
#     
#     print(f"Analyzing calibration image: {image_path}")
#     print(f"Image dimensions: {gray.shape[1]}x{gray.shape[0]} pixels")
#     
#     # Edge detection to find ruler marks
#     edges = cv2.Canny(gray, 50, 150, apertureSize=3)
#     
#     # Find lines using Hough transform
#     lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=100)
#     
#     if lines is None:
#         raise ValueError("No lines detected in calibration image")
#     
#     # Filter for vertical lines (ruler marks)
#     vertical_lines = []
#     for line in lines:
#         rho, theta = line[0]
#         # Check if line is approximately vertical (theta close to 0 or π)
#         if abs(theta) < np.pi/6 or abs(theta - np.pi) < np.pi/6:
#             vertical_lines.append((rho, theta))
#     
#     if len(vertical_lines) < 2:
#         raise ValueError("Need at least 2 vertical ruler marks for calibration")
#     
#     # Calculate x-coordinates of vertical lines
#     x_positions = []
#     for rho, theta in vertical_lines:
#         # For vertical lines, x = rho/cos(theta)
#         x = rho / np.cos(theta) if abs(np.cos(theta)) > 0.1 else rho
#         x_positions.append(x)
#     
#     x_positions = sorted(x_positions)
#     
#     # Calculate distances between consecutive marks
#     pixel_distances = []
#     for i in range(len(x_positions) - 1):
#         pixel_dist = abs(x_positions[i+1] - x_positions[i])
#         pixel_distances.append(pixel_dist)
#     
#     # Use median distance to avoid outliers
#     median_pixel_distance = np.median(pixel_distances)
#     
#     # Calculate calibration factor
#     calibration_m_per_pixel = (known_distance_mm / 1000.0) / median_pixel_distance
#     
#     print(f"Detected {len(vertical_lines)} vertical lines")
#     print(f"Median distance between marks: {median_pixel_distance:.2f} pixels")
#     print(f"Known real distance: {known_distance_mm} mm")
#     print(f"Calculated calibration: {calibration_m_per_pixel:.8f} m/pixel")
#     print(f"Or: {calibration_m_per_pixel*1000:.5f} mm/pixel")
#     
#     if show_debug:
#         # Visualize detected lines
#         line_image = image.copy()
#         for rho, theta in vertical_lines:
#             a = np.cos(theta)
#             b = np.sin(theta)
#             x0 = a * rho
#             y0 = b * rho
#             x1 = int(x0 + 1000 * (-b))
#             y1 = int(y0 + 1000 * (a))
#             x2 = int(x0 - 1000 * (-b))
#             y2 = int(y0 - 1000 * (a))
#             cv2.line(line_image, (x1, y1), (x2, y2), (0, 0, 255), 2)
#         
#         plt.figure(figsize=(15, 10))
#         
#         plt.subplot(2, 2, 1)
#         plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
#         plt.title('Original Calibration Image')
#         plt.axis('off')
#         
#         plt.subplot(2, 2, 2)
#         plt.imshow(edges, cmap='gray')
#         plt.title('Edge Detection')
#         plt.axis('off')
#         
#         plt.subplot(2, 2, 3)
#         plt.imshow(cv2.cvtColor(line_image, cv2.COLOR_BGR2RGB))
#         plt.title('Detected Vertical Lines')
#         plt.axis('off')
#         
#         plt.subplot(2, 2, 4)
#         plt.plot(x_positions, [1]*len(x_positions), 'ro-', markersize=8)
#         plt.title('Line Positions')
#         plt.xlabel('X Position (pixels)')
#         plt.ylabel('Detected Lines')
#         plt.grid(True)
#         
#         plt.tight_layout()
#         plt.show()
#     
#     return calibration_m_per_pixel

# def detect_checkerboard_calibration(image_path, checkerboard_size, square_size_mm, show_debug=True):
#     """
#     Detect checkerboard pattern for calibration.
#     
#     Args:
#         image_path (str): Path to calibration image with checkerboard
#         checkerboard_size (tuple): Number of internal corners (width, height)
#         square_size_mm (float): Size of each square in mm
#         show_debug (bool): Whether to show debug visualizations
#     
#     Returns:
#         float: Calibration factor in meters per pixel
#     """
#     # Load image
#     image = cv2.imread(image_path)
#     gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
#     
#     print(f"Analyzing checkerboard calibration image: {image_path}")
#     print(f"Looking for {checkerboard_size[0]}x{checkerboard_size[1]} corners")
#     print(f"Square size: {square_size_mm} mm")
#     
#     # Find checkerboard corners
#     ret, corners = cv2.findChessboardCorners(gray, checkerboard_size, None)
#     
#     if not ret:
#         raise ValueError(f"Could not detect checkerboard pattern with size {checkerboard_size}")
#     
#     # Refine corner positions
#     criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
#     corners = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
#     
#     # Calculate distances between adjacent corners
#     pixel_distances = []
#     
#     # Horizontal distances
#     for row in range(checkerboard_size[1]):
#         for col in range(checkerboard_size[0] - 1):
#             idx1 = row * checkerboard_size[0] + col
#             idx2 = row * checkerboard_size[0] + col + 1
#             dist = np.linalg.norm(corners[idx1][0] - corners[idx2][0])
#             pixel_distances.append(dist)
#     
#     # Vertical distances
#     for row in range(checkerboard_size[1] - 1):
#         for col in range(checkerboard_size[0]):
#             idx1 = row * checkerboard_size[0] + col
#             idx2 = (row + 1) * checkerboard_size[0] + col
#             dist = np.linalg.norm(corners[idx1][0] - corners[idx2][0])
#             pixel_distances.append(dist)
#     
#     # Use median distance
#     median_pixel_distance = np.median(pixel_distances)
#     
#     # Calculate calibration factor
#     calibration_m_per_pixel = (square_size_mm / 1000.0) / median_pixel_distance
#     
#     print(f"Detected {len(corners)} corners")
#     print(f"Median distance between corners: {median_pixel_distance:.2f} pixels")
#     print(f"Calculated calibration: {calibration_m_per_pixel:.8f} m/pixel")
#     print(f"Or: {calibration_m_per_pixel*1000:.5f} mm/pixel")
#     
#     if show_debug:
#         # Draw corners
#         corner_image = image.copy()
#         cv2.drawChessboardCorners(corner_image, checkerboard_size, corners, ret)
#         
#         plt.figure(figsize=(12, 6))
#         
#         plt.subplot(1, 2, 1)
#         plt.imshow(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
#         plt.title('Original Calibration Image')
#         plt.axis('off')
#         
#         plt.subplot(1, 2, 2)
#         plt.imshow(cv2.cvtColor(corner_image, cv2.COLOR_BGR2RGB))
#         plt.title('Detected Checkerboard Corners')
#         plt.axis('off')
#         
#         plt.tight_layout()
#         plt.show()
#     
#     return calibration_m_per_pixel

def manual_calibration(image_path, show_debug=True):
    """
    Manual calibration by clicking two points and entering the known distance.
    
    Args:
        image_path (str): Path to calibration image
        show_debug (bool): Whether to show debug visualizations
    
    Returns:
        tuple: (calibration_factor, distance_mm)
    """
    print("=== MANUAL CALIBRATION ===")
    print("Instructions:")
    print("1. Click on two points with known distance apart")
    print("2. Enter the real-world distance between these points")
    print("3. Enter the distance from camera to the calibration object")
    
    # Load and display image
    image = cv2.imread(image_path)
    
    # Global variables for mouse callback
    points = []
    
    def mouse_callback(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            points.append((x, y))
            cv2.circle(image, (x, y), 5, (0, 255, 0), -1)
            cv2.putText(image, f'P{len(points)}', (x+10, y-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.imshow('Calibration - Click 2 points', image)
            
            if len(points) == 2:
                # Draw line between points
                cv2.line(image, points[0], points[1], (255, 0, 0), 2)
                cv2.imshow('Calibration - Click 2 points', image)
    
    # Set up mouse callback
    cv2.namedWindow('Calibration - Click 2 points')
    cv2.setMouseCallback('Calibration - Click 2 points', mouse_callback)
    cv2.imshow('Calibration - Click 2 points', image)
    
    print("Click on two points in the image...")
    
    # Wait for two points to be selected
    while len(points) < 2:
        key = cv2.waitKey(1) & 0xFF
        if key == 27:  # ESC key
            cv2.destroyAllWindows()
            raise ValueError("Calibration cancelled")
    
    cv2.destroyAllWindows()
    
    # Calculate pixel distance
    pixel_distance = np.sqrt((points[1][0] - points[0][0])**2 + 
                            (points[1][1] - points[0][1])**2)
    
    print(f"Selected points: {points[0]} and {points[1]}")
    print(f"Pixel distance: {pixel_distance:.2f} pixels")
    
    # Get real-world distance from user
    while True:
        try:
            real_distance_mm = float(input("Enter the real-world distance between these points (in mm): "))
            break
        except ValueError:
            print("Please enter a valid number")
    
    # Get distance to calibration object
    while True:
        try:
            distance_to_object_mm = float(input("Enter distance from camera to calibration object (in mm): "))
            break
        except ValueError:
            print("Please enter a valid number")
    
    # Calculate calibration
    calibration_m_per_pixel = (real_distance_mm / 1000.0) / pixel_distance
    
    print(f"Real distance: {real_distance_mm} mm")
    print(f"Distance to calibration object: {distance_to_object_mm} mm")
    print(f"Calculated calibration: {calibration_m_per_pixel:.8f} m/pixel")
    print(f"Or: {calibration_m_per_pixel*1000:.5f} mm/pixel")
    
    return calibration_m_per_pixel, distance_to_object_mm

def save_calibration(calibration_value, distance_mm, filename="../dataset/calibration.json"):
    """Save calibration value with distance information to file"""
    calibration_data = {
        "calibration_m_per_pixel": calibration_value,
        "calibration_mm_per_pixel": calibration_value * 1000,
        "reference_distance_mm": distance_mm,
        "description": "Camera calibration for pixel to real-world distance conversion"
    }
    
    # Ensure the directory exists
    Path(filename).parent.mkdir(parents=True, exist_ok=True)
    
    with open(filename, 'w') as f:
        json.dump(calibration_data, f, indent=4)
    
    print(f"Calibration saved to {filename}")
    print(f"Reference distance: {distance_mm} mm")

def load_calibration(filename="../dataset/calibration.json"):
    """Load calibration value from file"""
    try:
        with open(filename, 'r') as f:
            calibration_data = json.load(f)
        
        calibration = calibration_data["calibration_m_per_pixel"]
        distance = calibration_data.get("reference_distance_mm", None)
        
        return calibration, distance
    except FileNotFoundError:
        print(f"Calibration file {filename} not found")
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
    
    print(f"Original calibration at {original_distance}mm: {original_calibration:.8f} m/pixel")
    print(f"Corrected calibration at {target_distance}mm: {corrected_calibration:.8f} m/pixel")
    print(f"Distance correction factor: {target_distance / original_distance:.4f}")
    
    return corrected_calibration

def main():
    print("=== CAMERA CALIBRATION TOOL ===")
    print("Choose calibration method:")
    print("1. Manual calibration (click two points)")
    # print("2. Ruler/scale calibration (automatic detection)")  # Commented out
    # print("3. Checkerboard calibration")  # Commented out
    print("2. Load existing calibration")
    
    choice = input("Enter choice (1-2): ").strip()
    
    if choice == "1":
        image_path = input("Enter path to calibration image: ").strip()
        if not Path(image_path).exists():
            print("Image file not found!")
            return
        
        calibration, distance = manual_calibration(image_path)
        save_calibration(calibration, distance)
        
    # elif choice == "2":
    #     image_path = input("Enter path to ruler/scale image: ").strip()
    #     if not Path(image_path).exists():
    #         print("Image file not found!")
    #         return
    #     
    #     known_distance = float(input("Enter distance between ruler marks (mm): "))
    #     calibration = detect_ruler_marks(image_path, known_distance)
    #     save_calibration(calibration)
    #     
    # elif choice == "3":
    #     image_path = input("Enter path to checkerboard image: ").strip()
    #     if not Path(image_path).exists():
    #         print("Image file not found!")
    #         return
    #     
    #     width = int(input("Enter checkerboard width (internal corners): "))
    #     height = int(input("Enter checkerboard height (internal corners): "))
    #     square_size = float(input("Enter square size (mm): "))
    #     
    #     calibration = detect_checkerboard_calibration(image_path, (width, height), square_size)
    #     save_calibration(calibration)
        
    elif choice == "2":
        filename = input("Enter calibration file name (default: ../dataset/calibration.json): ").strip()
        if not filename:
            filename = "../dataset/calibration.json"
        
        calibration, distance = load_calibration(filename)
        if calibration:
            print(f"Loaded calibration: {calibration:.8f} m/pixel")
            print(f"Or: {calibration*1000:.5f} mm/pixel")
            if distance:
                print(f"Reference distance: {distance} mm")
            else:
                print("No reference distance information available")
    
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    main()
