import numpy as np
import base64
from io import BytesIO
from PIL import Image
from scipy.ndimage import label, distance_transform_edt, binary_dilation, generate_binary_structure
from typing import Dict, Tuple

# Color mapping
COLORS = {
    0: (139, 69, 19),     # Infrastructure (Brown)
    1: (34, 139, 34),     # Green
    2: (70, 70, 70),      # Road (Gray)
    3: (245, 222, 179),   # Free/Land (Wheat)
    4: (0, 0, 255),       # Blue/Water
    255: (0, 0, 0)        # None (Black)
}

class RoadBuilder:
    """
    Unified road network generation with two methods:
    - 'fixed': Fixed-direction road growth (4 cardinal directions)
    - 'pca': PCA-based road alignment (detects existing road angles)
    """
    
    def __init__(self, method: str = 'pca'):
        self.method = method
        
    # ========== FIXED DIRECTION METHOD (test2.py) ==========
    
    def fill_slice_fixed(self, road_map: np.ndarray, y: int, x: int, 
                        half: int, direction: Tuple[int, int]):
        """Fill road slice in fixed direction"""
        h, w = road_map.shape
        if direction[0] == 0:  # Horizontal
            y_low, y_high = max(0, y - half), min(h, y + half + 1)
            road_map[y_low:y_high, x] = 1
        else:  # Vertical
            x_low, x_high = max(0, x - half), min(w, x + half + 1)
            road_map[y, x_low:x_high] = 1
    
    def grow_road_fixed(self, temp_layer: np.ndarray, static_obstacles: np.ndarray,
                       start_pos: Tuple[int, int], width: float, 
                       direction: Tuple[int, int]):
        """Grow road in fixed cardinal direction"""
        h, w = temp_layer.shape
        cy, cx = start_pos
        half = int(width // 2)
        curr_y, curr_x = cy, cx
        
        while 0 <= curr_y < h and 0 <= curr_x < w:
            self.fill_slice_fixed(temp_layer, curr_y, curr_x, half, direction)
            if static_obstacles[curr_y, curr_x]:
                break
            curr_y += direction[0]
            curr_x += direction[1]
    
    # ========== PCA-BASED METHOD (test3.py) ==========
    
    def get_road_vectors(self, env: np.ndarray) -> list:
        """
        Detect existing road angles using PCA on road pixels
        Returns 4 directional vectors aligned with existing roads
        """
        y, x = np.where(env == 2)
        
        # If insufficient road pixels, fall back to cardinal directions
        if len(x) < 20:
            return [np.array([0, 1]), np.array([0, -1]), 
                   np.array([1, 0]), np.array([-1, 0])]
        
        coords = np.column_stack((y, x))
        
        # Compute covariance and eigenvectors
        cov = np.cov(coords.T)
        eigenvalues, eigenvectors = np.linalg.eig(cov)
        
        # Sort by eigenvalue magnitude
        idx = np.argsort(eigenvalues)[::-1]
        v_parallel = eigenvectors[:, idx[0]]  # Primary direction
        v_perp = eigenvectors[:, idx[1]]      # Perpendicular direction
        
        # Return 4 directions (parallel and perpendicular, both ways)
        return [v_parallel, -v_parallel, v_perp, -v_perp]
    
    def grow_road_vectorized(self, temp_layer: np.ndarray, static_obstacles: np.ndarray,
                            start_pos: Tuple[int, int], width: float, 
                            direction_vec: np.ndarray):
        """Grow road along arbitrary vector direction (PCA-aligned)"""
        h, w = temp_layer.shape
        curr_pos = np.array([float(start_pos[0]), float(start_pos[1])])
        half = width / 2
        
        # Perpendicular vector for road width
        draw_vec = np.array([-direction_vec[1], direction_vec[0]])
        
        max_dist = int(np.sqrt(h**2 + w**2))
        
        for _ in range(max_dist):
            iy, ix = int(round(curr_pos[0])), int(round(curr_pos[1]))
            
            if not (0 <= iy < h and 0 <= ix < w) or static_obstacles[iy, ix]:
                break
            
            # Draw road width
            num_samples = int(width * 2)
            offsets = np.linspace(-half, half, num_samples)
            for offset in offsets:
                dy = int(round(curr_pos[0] + offset * draw_vec[0]))
                dx = int(round(curr_pos[1] + offset * draw_vec[1]))
                if 0 <= dy < h and 0 <= dx < w:
                    temp_layer[dy, dx] = 1
            
            curr_pos += direction_vec
    
    # ========== UNIFIED ROAD GENERATION ==========
    
    def solve_roads_iteratively(self, env: np.ndarray, threshold: int = 50, 
                                start_width: int = 15, decay: float = 0.6, 
                                max_iters: int = 4) -> np.ndarray:
        """
        Iteratively grow road network from isolated land regions
        """
        h, w = env.shape
        road_map = np.zeros((h, w), dtype=np.uint8)
        current_width = start_width
        
        # Get directional vectors based on method
        if self.method == 'pca':
            vectors = self.get_road_vectors(env)
        else:  # 'fixed'
            vectors = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        
        for iteration in range(max_iters):
            # Define obstacles (infrastructure, existing roads, water)
            if self.method == 'pca':
                static_obstacles = (env == 0) | (env == 2) | (env == 4) | (road_map == 1)
            else:
                static_obstacles = (env == 2) | (road_map == 1)
            
            # Distance transform to find isolated regions
            dist_map = distance_transform_edt(~static_obstacles)
            free_space_mask = (env == 3) & (road_map == 0)
            labeled_array, num_features = label(free_space_mask)
            
            if num_features == 0:
                break
            
            # Find centroids of isolated regions
            seeds = []
            for region_id in range(1, num_features + 1):
                coords = np.where(labeled_array == region_id)
                if len(coords[0]) < 150:  # Skip small regions
                    continue
                
                cy, cx = int(np.mean(coords[0])), int(np.mean(coords[1]))
                if dist_map[cy, cx] > threshold:
                    seeds.append((cy, cx))
            
            if not seeds:
                break
            
            # Grow roads from seeds
            iteration_layer = np.zeros((h, w), dtype=np.uint8)
            for seed in seeds:
                if self.method == 'pca':
                    for v in vectors:
                        self.grow_road_vectorized(iteration_layer, static_obstacles, 
                                                 seed, current_width, v)
                else:  # 'fixed'
                    for direction in vectors:
                        self.grow_road_fixed(iteration_layer, static_obstacles, 
                                           seed, current_width, direction)
            
            # Merge with existing road map
            road_map = np.maximum(road_map, iteration_layer)
            
            # Decay road width for next iteration
            current_width = max(2 if self.method == 'fixed' else 4, current_width * decay)
        
        return road_map
    
    def apply_green_cover(self, env: np.ndarray, road_mask: np.ndarray, 
                         green_width: int = 8) -> np.ndarray:
        """Apply green buffer zones around roads"""
        updated_env = env.copy()
        updated_env[road_mask == 1] = 2  # Set generated roads
        
        # Dilate roads to create green buffer
        all_roads = (updated_env == 2)
        struct = generate_binary_structure(2, 2)
        dilated_roads = binary_dilation(all_roads, structure=struct, iterations=green_width)
        
        # Green zone is dilated area minus roads, only on free land
        green_zone_mask = dilated_roads & (env == 3) & (updated_env != 2)
        updated_env[green_zone_mask] = 1
        
        return updated_env
    
    def map_to_rgb(self, env_array: np.ndarray) -> np.ndarray:
        """Convert environment array to RGB image"""
        h, w = env_array.shape
        rgb_img = np.zeros((h, w, 3), dtype=np.uint8)
        
        for val, color in COLORS.items():
            rgb_img[env_array == val] = color
        
        return rgb_img
    
    def rgb_to_base64(self, rgb_img: np.ndarray) -> str:
        """Convert RGB image to base64 string"""
        pil_img = Image.fromarray(rgb_img)
        buffer = BytesIO()
        pil_img.save(buffer, format='PNG')
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        return f'data:image/png;base64,{img_base64}'
    
    def build_road_network(self, env: np.ndarray, params: Dict) -> Dict:
        """
        Main entry point for road network generation
        
        Args:
            env: Environment array from segmentation
            params: Dict with keys:
                - threshold: distance threshold for road seeding (30-80)
                - start_width: initial road width (8-24)
                - decay: width reduction per iteration (0.4-0.8)
                - max_iters: number of growth iterations (2-6)
                - green_width: green buffer zone size (3-20)
        
        Returns:
            Dict with final_env, visualization, and metrics
        """
        # Extract parameters with defaults
        threshold = params.get('threshold', 50)
        start_width = params.get('start_width', 15)
        decay = params.get('decay', 0.6)
        max_iters = params.get('max_iters', 4)
        green_width = params.get('green_width', 10)
        
        # Generate road network
        road_network = self.solve_roads_iteratively(
            env, threshold, start_width, decay, max_iters
        )
        
        # Apply green cover
        final_env = self.apply_green_cover(env, road_network, green_width)
        
        # Generate visualization
        rgb_output = self.map_to_rgb(final_env)
        visualization = self.rgb_to_base64(rgb_output)
        
        # Calculate metrics
        total_pixels = env.size
        new_roads = np.sum(road_network == 1)
        new_green = np.sum((final_env == 1) & (env != 1))
        
        metrics = {
            'method': self.method,
            'new_roads_pixels': int(new_roads),
            'new_green_pixels': int(new_green),
            'road_coverage': round(new_roads / total_pixels * 100, 2),
            'green_coverage': round(new_green / total_pixels * 100, 2),
            'iterations_completed': max_iters
        }
        
        return {
            'final_env': final_env.tolist(),
            'visualization': visualization,
            'metrics': metrics
        }


def generate_roads(env_path: str, method: str = 'pca', params: Dict = None) -> Dict:
    """
    Standalone function for road generation API
    
    Args:
        env_path: Path to env.npy file
        method: 'pca' or 'fixed'
        params: Generation parameters
    
    Returns:
        Dict with results and visualization
    """
    env = np.load(env_path)
    
    if params is None:
        params = {}
    
    builder = RoadBuilder(method=method)
    return builder.build_road_network(env, params)
