import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import label, distance_transform_edt, binary_dilation, generate_binary_structure

def fill_slice(road_map, y, x, half, direction):
    h, w = road_map.shape
    if direction[0] == 0:
        y_low, y_high = max(0, y - half), min(h, y + half + 1)
        road_map[y_low:y_high, x] = 1
    else:
        x_low, x_high = max(0, x - half), min(w, x + half + 1)
        road_map[y, x_low:x_high] = 1

def grow_road(temp_layer, static_obstacles, start_pos, width, direction):
    h, w = temp_layer.shape
    cy, cx = start_pos
    half = int(width // 2)
    curr_y, curr_x = cy, cx
    while 0 <= curr_y < h and 0 <= curr_x < w:
        fill_slice(temp_layer, curr_y, curr_x, half, direction)
        if static_obstacles[curr_y, curr_x]:
            break
        curr_y += direction[0]
        curr_x += direction[1]

def solve_roads_iteratively(env, threshold=60, start_width=15, decay=0.6, max_iters=5):
    h, w = env.shape
    road_map = np.zeros((h, w), dtype=np.uint8)
    current_width = start_width
    for i in range(max_iters):
        static_obstacles = (env == 2) | (road_map == 1)
        dist_map = distance_transform_edt(~static_obstacles)
        free_space_mask = (env == 3) & (road_map == 0)
        labeled_array, num_features = label(free_space_mask)
        if num_features == 0: break
        centroids_to_fix = []
        for region_id in range(1, num_features + 1):
            coords = np.where(labeled_array == region_id)
            if len(coords[0]) < 150: continue
            cy, cx = int(np.mean(coords[0])), int(np.mean(coords[1]))
            if dist_map[cy, cx] > threshold:
                centroids_to_fix.append((cy, cx))
        if not centroids_to_fix: break
        iteration_layer = np.zeros((h, w), dtype=np.uint8)
        for center in centroids_to_fix:
            for direction in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                grow_road(iteration_layer, static_obstacles, center, current_width, direction)
        road_map = np.maximum(road_map, iteration_layer)
        current_width = max(2, current_width * decay)
    return road_map

def apply_green_cover(env, road_mask, green_width=3):
    updated_env = env.copy()
    updated_env[road_mask == 1] = 2
    all_roads = (updated_env == 2)
    struct = generate_binary_structure(2, 2) 
    dilated_roads = binary_dilation(all_roads, structure=struct, iterations=green_width)
    green_zone_mask = dilated_roads & (env == 3) & (updated_env != 2)
    updated_env[green_zone_mask] = 1
    return updated_env

def map_to_rgb(env_array):
    """Converts the integer environment map to an RGB image."""
    COLORS = {
        0: (139, 69, 19),   # Brown
        1: (0, 255, 0),     # Green (Green cover)
        2: (120, 120, 120), # Gray (Roads)
        3: (255, 255, 0),   # Yellow (Land)
        4: (0, 0, 255),     # Blue
        255: (0, 0, 0)      # Black
    }
    
    h, w = env_array.shape
    rgb_img = np.zeros((h, w, 3), dtype=np.uint8)
    
    for val, color in COLORS.items():
        rgb_img[env_array == val] = color
        
    return rgb_img

env = np.load('./temp/env.npy')

road_network = solve_roads_iteratively(env, threshold=50, start_width=16)

final_env = apply_green_cover(env, road_network, green_width=10)

rgb_output = map_to_rgb(final_env)

plt.figure(figsize=(10, 10))
plt.imshow(rgb_output)
plt.title("Final Output with Fixed RGB Colors")
plt.axis('off')
plt.show()