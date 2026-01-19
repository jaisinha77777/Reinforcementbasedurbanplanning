import os
import cv2
import random
import base64
import numpy as np
from io import BytesIO
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# =======================
# SEMANTIC DEFINITIONS
# =======================
ENCODINGS = {
    'I': 0, 'G': 1, 'R': 2, 'F': 3, 'B': 4, 'N': 255
}

COLORS = {
    0: (139, 69, 19),     # Infrastructure (Brown)
    1: (0, 255, 0),       # Green
    2: (120, 120, 120),   # Road (Gray)
    3: (255, 255, 0),     # Free/Land (Yellow)
    4: (0, 0, 255),       # Blue/Water
    255: (0, 0, 0)        # None (Black)
}

# =======================
# K-MEANS SEGMENTATION
# =======================
def dist(a, b):
    return np.sqrt(np.sum((b - a) ** 2, axis=2))

def segment_image(input_image, num_clusters=7, max_iterations=10):
    """
    Segment image using K-means clustering
    Returns: (clusters, nearest) where clusters are centroids and nearest is pixel assignment
    """
    img = cv2.cvtColor(input_image, cv2.COLOR_BGR2HSV)
    img = cv2.GaussianBlur(img, (3, 5), 0)
    img = np.array(cv2.split(img)).transpose(1, 2, 0)

    # Initialize random cluster centroids
    clusters = [
        np.array([random.randint(0, 255),
                  random.randint(0, 255),
                  random.randint(0, 255)], dtype=float)
        for _ in range(num_clusters)
    ]

    # K-means iteration
    for _ in range(max_iterations):
        distances = [dist(img, c) for c in clusters]
        nearest = np.argmin(distances, axis=0)

        new_clusters = []
        for i in range(num_clusters):
            mask = (nearest == i)
            if np.any(mask):
                new_clusters.append(np.mean(img[mask], axis=0))
            else:
                new_clusters.append(clusters[i])

        if np.allclose(clusters, new_clusters, atol=1):
            break
        clusters = new_clusters

    return np.array(clusters, dtype=np.uint8), nearest

def generate_cluster_images(original_img, clusters, nearest):
    """
    Generate individual cluster images for frontend display
    Returns: list of base64-encoded cluster images
    """
    num_clusters = len(clusters)
    cluster_data = []

    for i in range(num_clusters):
        img = np.zeros_like(original_img)
        img[nearest == i] = original_img[nearest == i]
        
        # Convert to base64
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img_rgb)
        buffer = BytesIO()
        pil_img.save(buffer, format='PNG')
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        cluster_data.append({
            'cluster_id': i,
            'image': f'data:image/png;base64,{img_base64}'
        })

    return cluster_data

# =======================
# ENV GENERATION
# =======================
def build_env_from_labels(original_img, nearest, cluster_labels):
    """
    Build environment array from cluster labels
    cluster_labels: dict mapping cluster_id -> label ('I', 'G', 'R', 'F', 'B', 'N')
    """
    h, w = original_img.shape[:2]
    env = np.zeros((h, w), dtype=np.uint8)
    num_clusters = len(set(nearest.flatten()))
    
    for i in range(num_clusters):
        label = cluster_labels.get(str(i))
        if label is None or label == 'N':
            continue
        mask = (nearest == i)
        env[mask] = ENCODINGS[label]
    
    return env

def visualize_env(env):
    """Convert environment array to RGB visualization"""
    img = np.zeros((*env.shape, 3), dtype=np.uint8)
    for code, color in COLORS.items():
        img[env == code] = color
    return img

def env_to_base64(env):
    """Convert environment array to base64 PNG"""
    rgb_img = visualize_env(env)
    pil_img = Image.fromarray(rgb_img)
    buffer = BytesIO()
    pil_img.save(buffer, format='PNG')
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    return f'data:image/png;base64,{img_base64}'

# =======================
# URBAN BLOCK DETECTION
# =======================
def detect_urban_blocks(env_img):
    """
    Detect urban blocks separated by roads
    Returns: (overlay_image, block_count)
    """
    img_rgb = env_img.copy()
    hsv = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2HSV)

    # Roads detection
    lower_road = np.array([0, 0, 140])
    upper_road = np.array([180, 80, 255])
    road_mask = cv2.inRange(hsv, lower_road, upper_road)
    edges = cv2.Canny(cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY), 30, 100)
    combined_roads = cv2.bitwise_or(road_mask, edges)
    kernel = np.ones((9, 9), np.uint8)
    combined_roads = cv2.morphologyEx(combined_roads, cv2.MORPH_CLOSE, kernel, iterations=3)
    combined_roads = cv2.dilate(combined_roads, kernel, iterations=2)

    # Green detection
    r, g, b = cv2.split(img_rgb)
    green_mask = (g > 120) & (g > r * 1.2) & (g > b * 1.2)
    urban_mask = (~green_mask).astype(np.uint8) * 255

    # Subtract roads
    urban_mask = cv2.bitwise_and(urban_mask, cv2.bitwise_not(combined_roads))
    urban_mask = cv2.morphologyEx(urban_mask, cv2.MORPH_CLOSE, kernel, iterations=2)

    # Connected components
    num_labels, labels, stats, centroids = cv2.connectedComponentsWithStats(urban_mask, connectivity=4)

    # Merge small islands
    min_area = 1500
    labels_new = np.zeros_like(labels)
    current_label = 1
    for i in range(1, num_labels):
        area = stats[i, cv2.CC_STAT_AREA]
        if area >= min_area:
            labels_new[labels == i] = current_label
            current_label += 1
        else:
            cx, cy = centroids[i]
            distances = [np.linalg.norm(np.array([cx, cy]) - np.array(centroids[j]))
                         for j in range(1, num_labels) if stats[j, cv2.CC_STAT_AREA] >= min_area]
            if len(distances) > 0:
                nearest = np.argmin(distances) + 1
                labels_new[labels == i] = nearest

    valid_block_indices = list(range(1, current_label))

    # Visualization
    final_overlay = img_rgb.copy()
    for label_idx in valid_block_indices:
        mask = (labels_new == label_idx).astype(np.uint8)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(final_overlay, contours, -1, (255, 0, 0), 3)
        coords = np.argwhere(mask)
        if len(coords) > 0:
            cx, cy = np.mean(coords, axis=0)
            cv2.putText(final_overlay, str(label_idx), (int(cy) - 15, int(cx) + 10),
                        cv2.FONT_HERSHEY_DUPLEX, 1.2, (255, 0, 0), 3)

    return final_overlay, len(valid_block_indices)

def blocks_to_base64(overlay_img):
    """Convert block overlay to base64"""
    pil_img = Image.fromarray(overlay_img)
    buffer = BytesIO()
    pil_img.save(buffer, format='PNG')
    img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    return f'data:image/png;base64,{img_base64}'
