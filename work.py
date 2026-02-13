import cv2
import numpy as np
import json
import os

def process_plot_layout(image_path, output_json="plots_output_temp.json", output_img="plots_annotated.jpg"):
    # 1. Load the image
    if not os.path.exists(image_path):
        print(f"Error: File '{image_path}' not found.")
        return

    img = cv2.imread(image_path)
    if img is None:
        print("Error: Could not load image. Check file format.")
        return

    # 2. Preprocessing
    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Thresholding: Ensure lines are strictly white (255) and background is black (0)
    # Adjust the threshold (127) if the lines are faint, but 50-127 is usually safe for this type of image.
    _, binary = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY)

    # 3. Morphological Operations (Crucial Step)
    # The white lines might have tiny gaps or be pixelated (from the screenshot).
    # We dilate them slightly to "close" the walls so the plots inside become sealed, closed loops.
    kernel = np.ones((3, 3), np.uint8)
    processed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
    # Optional: Dilate a bit more if lines are very thin
    processed = cv2.dilate(processed, kernel, iterations=1)

    # 4. Find Contours with RETR_TREE
    # RETR_TREE: Retrieves all contours and reconstructs a full hierarchy of nested contours.
    # This captures the internal "holes" (plots) inside the grid.
    contours, hierarchy = cv2.findContours(processed, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    plots_data = []
    plot_counter = 1
    
    # Create a copy of the image to draw debug boxes
    debug_img = img.copy()

    # Calculate total image area to filter out the "container" box (the whole map border)
    total_image_area = img.shape[0] * img.shape[1]

    print(f"Total contours found: {len(contours)}")

    if hierarchy is not None:
        # Hierarchy format: [Next, Previous, First_Child, Parent]
        # Iterate over all contours
        for i, cnt in enumerate(contours):
            
            # --- Geometric Filtering ---
            
            # 1. Filter by Area
            area = cv2.contourArea(cnt)
            
            # Min Area: Filter out noise/dots (e.g., < 200 pixels)
            # Max Area: Filter out the giant bounding box of the whole image (e.g., > 90% of image)
            if area < 200 or area > (total_image_area * 0.90):
                continue

            # 2. Polygon Approximation
            # Simplifies the jagged pixel edges into straight lines
            epsilon = 0.02 * cv2.arcLength(cnt, True)
            approx = cv2.approxPolyDP(cnt, epsilon, True)

            # 3. Shape Filter
            # Plots are generally 4-sided, but due to corners, might be 4-8 vertices.
            # We filter out lines or triangles (< 4 vertices).
            if len(approx) < 4:
                continue

            # --- Extraction ---
            
            # Get bounding rect (useful for sorting or simple representation)
            x, y, w, h = cv2.boundingRect(approx)
            
            # Convert polygon points to standard Python int list (for JSON)
            poly_coords = []
            for point in approx:
                poly_coords.append([int(point[0][0]), int(point[0][1])])

            # Store Data
            plot_id = f"PLOT_{plot_counter:03d}"
            
            plot_obj = {
                "id": plot_id,
                "coords": poly_coords,
                "area_pixel": float(area),
                "center": [int(x + w/2), int(y + h/2)] # simple centroid
            }
            plots_data.append(plot_obj)

            # --- Visualization ---
            # Draw the contour in Green
            cv2.drawContours(debug_img, [approx], -1, (0, 255, 0), 2)
            # Write the ID in Red
            cv2.putText(debug_img, str(plot_counter), (x + 10, y + 20), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)

            plot_counter += 1

    # 5. Output Results
    # Save the annotated image so you can see what was detected
    cv2.imwrite(output_img, debug_img)
    print(f"Saved annotated image to: {output_img}")

    # Save the JSON data
    with open(output_json, "w") as f:
        json.dump(plots_data, f, indent=2)
    print(f"Saved JSON data to: {output_json}")
    print(f"Successfully extracted {len(plots_data)} plots.")

if __name__ == "__main__":
    # Replace with your actual image filename
    image_filename = "layout_black_white.png" 
    process_plot_layout(image_filename)