import os
import cv2
import random
import argparse
import numpy as np
import matplotlib.pyplot as plt

# =======================
# SEMANTIC DEFINITIONS
# =======================
ENCODINGS = {
    'I': 0, 'G': 1, 'R': 2, 'F': 3, 'B': 4, 'N': 255
}

COLORS = {
    0: (139, 69, 19), 1: (0, 255, 0), 2: (120, 120, 120),
    3: (255, 255, 0), 4: (0, 0, 255), 255: (0, 0, 0)
}

LABEL_KEYS = {
    ord('i'): 'I', ord('g'): 'G', ord('r'): 'R',
    ord('f'): 'F', ord('b'): 'B', ord('n'): 'N'
}

# =======================
# K-MEANS SEGMENTATION
# =======================
def dist(a, b):
    return np.sqrt(np.sum((b - a) ** 2, axis=2))

def segment_image(input_image, num_clusters=7, max_iterations=10):
    img = cv2.cvtColor(input_image, cv2.COLOR_BGR2HSV)
    img = cv2.GaussianBlur(img, (3, 5), 0)
    img = np.array(cv2.split(img)).transpose(1, 2, 0)

    clusters = [
        np.array([random.randint(0, 255),
                  random.randint(0, 255),
                  random.randint(0, 255)], dtype=float)
        for _ in range(num_clusters)
    ]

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

# =======================
# INTERACTIVE CLUSTER EDITOR
# =======================
def edit_cluster_mask(original_img, clusters, nearest):
    h, w = original_img.shape[:2]
    num_clusters = len(clusters)

    cluster_imgs = []
    for i in range(num_clusters):
        img = np.zeros_like(original_img)
        img[nearest == i] = original_img[nearest == i]
        cluster_imgs.append(img)

    base_cluster_imgs = [img.copy() for img in cluster_imgs]
    cluster_labels = {i: None for i in range(num_clusters)}

    idx = 0
    scale = 0.6
    brush = 18
    brush_min, brush_max = 4, 80
    erase_mode = True
    overlay = False
    drawing = False
    mouse_x, mouse_y = -1, -1

    def make_brush(size):
        ax = np.linspace(-(size - 1) / 2., (size - 1) / 2., size)
        xx, yy = np.meshgrid(ax, ax)
        kernel = np.exp(-(xx ** 2 + yy ** 2) / (2 * (size / 3) ** 2))
        return kernel / kernel.max()

    brush_kernel = make_brush(brush * 2 + 1)

    def apply_brush(img, base, x, y):
        r = brush
        y1, y2 = max(0, y - r), min(h, y + r + 1)
        x1, x2 = max(0, x - r), min(w, x + r + 1)
        ky1, ky2 = r - (y - y1), r + (y2 - y)
        kx1, kx2 = r - (x - x1), r + (x2 - x)
        k = brush_kernel[ky1:ky2, kx1:kx2][:, :, None]

        if erase_mode:
            img[y1:y2, x1:x2] = (img[y1:y2, x1:x2] * (1 - k)).astype(np.uint8)
        else:
            img[y1:y2, x1:x2] = (img[y1:y2, x1:x2]*(1-k) + base[y1:y2, x1:x2]*k).astype(np.uint8)

    def mouse(event, x, y, flags, param):
        nonlocal drawing, mouse_x, mouse_y
        w_scaled = int(w * scale)
        if x < w_scaled:
            mouse_x, mouse_y = -1, -1
            return
        mouse_x = int((x - w_scaled) / scale)
        mouse_y = int(y / scale)

        if event == cv2.EVENT_LBUTTONDOWN:
            drawing = True
        elif event == cv2.EVENT_MOUSEMOVE and drawing:
            apply_brush(cluster_imgs[idx], base_cluster_imgs[idx], mouse_x, mouse_y)
        elif event == cv2.EVENT_LBUTTONUP:
            drawing = False

    cv2.namedWindow("Editor", cv2.WINDOW_NORMAL)
    cv2.setMouseCallback("Editor", mouse)

    while True:
        left = cv2.resize(original_img, None, fx=scale, fy=scale)
        right = cluster_imgs[idx].copy()
        if overlay:
            right = (0.6*right + 0.4*original_img).astype(np.uint8)
        right = cv2.resize(right, None, fx=scale, fy=scale)
        combined = np.hstack([left, right])

        if mouse_x >= 0:
            cv2.circle(combined, (int(mouse_x*scale+left.shape[1]), int(mouse_y*scale)), int(brush*scale), (0,0,255), 2)

        label = cluster_labels[idx] or "UNASSIGNED"
        text = f"Cluster {idx+1}/{num_clusters} | Label: {label} | Mode: {'Erase' if erase_mode else 'Restore'} | Brush: {brush} | [SPACE toggle] [I G R F B N]"
        cv2.putText(combined, text, (20,30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

        cv2.imshow("Editor", combined)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('q'): break
        if key == ord(' '): erase_mode = not erase_mode
        if key == ord('o'): overlay = not overlay
        if key in [ord('+'), ord('=')]: 
            brush = min(brush_max, brush+2)
            brush_kernel = make_brush(brush*2+1)
        if key == ord('-'): 
            brush = max(brush_min, brush-2)
            brush_kernel = make_brush(brush*2+1)
        if key == 81: idx = (idx-1)%num_clusters
        if key == 83: idx = (idx+1)%num_clusters
        if key in LABEL_KEYS: cluster_labels[idx] = LABEL_KEYS[key]

    cv2.destroyAllWindows()
    return cluster_imgs, cluster_labels

# =======================
# ENV GENERATION
# =======================
def build_env(cluster_imgs, cluster_labels):
    h, w, _ = cluster_imgs[0].shape
    env = np.zeros((h, w), dtype=np.uint8)
    for i, img in enumerate(cluster_imgs):
        label = cluster_labels[i]
        if label is None or label == 'N': continue
        mask = np.any(img > 0, axis=2)
        env[mask] = ENCODINGS[label]
    return env

def visualize_env(env):
    img = np.zeros((*env.shape,3), dtype=np.uint8)
    for code, color in COLORS.items():
        img[env==code] = color
    return img

# =======================
# URBAN BLOCK DETECTION
# =======================
def detect_urban_blocks(env_img):
    img_rgb = env_img.copy()
    hsv = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2HSV)

    # Roads
    lower_road = np.array([0, 0, 140])
    upper_road = np.array([180, 80, 255])
    road_mask = cv2.inRange(hsv, lower_road, upper_road)
    edges = cv2.Canny(cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY), 30, 100)
    combined_roads = cv2.bitwise_or(road_mask, edges)
    kernel = np.ones((9,9), np.uint8)
    combined_roads = cv2.morphologyEx(combined_roads, cv2.MORPH_CLOSE, kernel, iterations=3)
    combined_roads = cv2.dilate(combined_roads, kernel, iterations=2)

    # Green detection
    r, g, b = cv2.split(img_rgb)
    green_mask = (g > 120) & (g > r*1.2) & (g > b*1.2)
    urban_mask = (~green_mask).astype(np.uint8)*255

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
            labels_new[labels==i] = current_label
            current_label += 1
        else:
            cx, cy = centroids[i]
            distances = [np.linalg.norm(np.array([cx, cy]) - np.array(centroids[j]))
                         for j in range(1,num_labels) if stats[j, cv2.CC_STAT_AREA]>=min_area]
            if len(distances) > 0:
                nearest = np.argmin(distances)+1
                labels_new[labels==i] = nearest

    valid_block_indices = list(range(1, current_label))

    # Visualization
    final_overlay = img_rgb.copy()
    for label_idx in valid_block_indices:
        mask = (labels_new==label_idx).astype(np.uint8)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(final_overlay, contours, -1, (255,0,0), 3)
        cx, cy = np.mean(np.argwhere(mask), axis=0)
        cv2.putText(final_overlay, str(label_idx), (int(cy)-15, int(cx)+10),
                    cv2.FONT_HERSHEY_DUPLEX, 1.2, (255,0,0),3)

    return final_overlay, len(valid_block_indices)

# =======================
# MAIN
# =======================
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, help="Path to input image")
    parser.add_argument("--clusters", type=int, default=7)
    args = parser.parse_args()

    os.makedirs("temp", exist_ok=True)

    image = cv2.imread(args.input)
    clusters, nearest = segment_image(image, args.clusters)
    cluster_imgs, cluster_labels = edit_cluster_mask(image, clusters, nearest)

    if None in cluster_labels.values():
        raise RuntimeError("Some clusters are not assigned a semantic label.")

    env = build_env(cluster_imgs, cluster_labels)
    np.save("temp/env.npy", env)
    env_vis = visualize_env(env)
    plt.imshow(env_vis)
    plt.axis("off")
    plt.savefig("temp/generated_environment.png", dpi=300)
    plt.show()

    # Urban block detection
    final_overlay, block_count = detect_urban_blocks(env_vis)
    plt.figure(figsize=(12,10))
    plt.imshow(final_overlay)
    plt.axis("off")
    plt.title(f"Urban Blocks (Road-Separated): {block_count} Blocks Identified")
    plt.savefig("temp/urban_blocks_outlined.png")
    plt.show()
    print(f"Urban block count: {block_count}")
