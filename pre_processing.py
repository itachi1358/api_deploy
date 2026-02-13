import cv2
import numpy as np

def preprocess_image_logic(input_path, output_path):
    image = cv2.imread(input_path)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blurred, 65, 145)
    kernel = np.ones((2,2), np.uint8)
    thick_edges = cv2.dilate(edges, kernel, iterations=1)
    cv2.imwrite(output_path, thick_edges)