import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import label, distance_transform_edt, binary_dilation, generate_binary_structure

def get_road_vectors(env):
    y, x = np.where(env == 2)
    
    if len(x) < 20:
        return [np.array([0, 1]), np.array([0, -1]), np.array([1, 0]), np.array([-1, 0])]
    
    coords = np.column_stack((y, x))
    
    cov = np.cov(coords.T)
    
    eigenvalues, eigenvectors = np.linalg.eig(cov)

    idx = np.argsort(eigenvalues)[::-1]
    v_parallel = eigenvectors[:, idx[0]] 
    v_perp = eigenvectors[:, idx[1]]     
    
    return [v_parallel, -v_parallel, v_perp, -v_perp]

def grow_road_vectorized(temp_layer, static_obstacles, start_pos, width, direction_vec):
    h, w = temp_layer.shape
    curr_pos = np.array([float(start_pos[0]), float(start_pos[1])])
    half = width / 2
    
    draw_vec = np.array([-direction_vec[1], direction_vec[0]])
    
    max_dist = int(np.sqrt(h**2 + w**2))
    
    for _ in range(max_dist):
        iy, ix = int(round(curr_pos[0])), int(round(curr_pos[1]))
        
        if not (0 <= iy < h and 0 <= ix < w) or static_obstacles[iy, ix]:
            break
            
        num_samples = int(width * 2)
        offsets = np.linspace(-half, half, num_samples)
        for offset in offsets:
            dy = int(round(curr_pos[0] + offset * draw_vec[0]))
            dx = int(round(curr_pos[1] + offset * draw_vec[1]))
            if 0 <= dy < h and 0 <= dx < w:
                temp_layer[dy, dx] = 1
                
        curr_pos += direction_vec

def solve_roads_iteratively(env, threshold=45, start_width=16, decay=0.6, max_iters=4):
    h, w = env.shape
    road_map = np.zeros((h, w), dtype=np.uint8)
    current_width = start_width
    
    vectors = get_road_vectors(env)
    
    for i in range(max_iters):
        static_obstacles = (env == 0) | (env == 2) | (env == 4) | (road_map == 1)
        
        dist_map = distance_transform_edt(~static_obstacles)
        free_space_mask = (env == 3) & (road_map == 0)
        labeled_array, num_features = label(free_space_mask)
        
        if num_features == 0: break
        
        seeds = []
        for region_id in range(1, num_features + 1):
            coords = np.where(labeled_array == region_id)
            if len(coords[0]) < 150: continue
            
            cy, cx = int(np.mean(coords[0])), int(np.mean(coords[1]))
            if dist_map[cy, cx] > threshold:
                seeds.append((cy, cx))
        
        if not seeds: break
        
        iteration_layer = np.zeros((h, w), dtype=np.uint8)
        for seed in seeds:
            for v in vectors:
                grow_road_vectorized(iteration_layer, static_obstacles, seed, current_width, v)
        
        road_map = np.maximum(road_map, iteration_layer)
        current_width = max(4, current_width * decay)
        
    return road_map

def apply_green_cover(env, road_mask, green_width=8):
    updated_env = env.copy()
    updated_env[road_mask == 1] = 2
    
    all_roads = (updated_env == 2)
    struct = generate_binary_structure(2, 2) 
    dilated_roads = binary_dilation(all_roads, structure=struct, iterations=green_width)
    
    green_zone_mask = dilated_roads & (env == 3) & (updated_env != 2)
    updated_env[green_zone_mask] = 1
    return updated_env

def map_to_rgb(env_array):
    COLORS = {
        0: (139, 69, 19),   # Brown
        1: (34, 139, 34),   # Green
        2: (70, 70, 70),     # Gray (Roads)
        3: (245, 222, 179), # Wheat/Yellow (Land)
        4: (0, 0, 255),     # Blue
        255: (0, 0, 0)      # Black
    }
    h, w = env_array.shape
    rgb_img = np.zeros((h, w, 3), dtype=np.uint8)
    for val, color in COLORS.items():
        rgb_img[env_array == val] = color
    return rgb_img

env = np.load('./temp/env.npy')

road_network = solve_roads_iteratively(env, threshold=50, start_width=15)
final_env = apply_green_cover(env, road_network, green_width=12)
np.save('./temp/final_env.npy', final_env)
rgb_output = map_to_rgb(final_env)

plt.figure(figsize=(10, 10))
plt.imshow(rgb_output)
plt.title("Grid Aligned to Existing Road Angle")
plt.axis('off')
plt.show()
