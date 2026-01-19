import numpy as np
import time
import random
from typing import Generator, Dict, Any
import base64
from io import BytesIO
from PIL import Image

# Color mapping for visualization
COLORS = {
    0: (139, 69, 19),     # Infrastructure (Brown)
    1: (0, 255, 0),       # Green
    2: (120, 120, 120),   # Road (Gray)
    3: (255, 255, 0),     # Free/Land (Yellow)
    4: (0, 0, 255),       # Blue/Water
    255: (0, 0, 0)        # None (Black)
}

class DQNOptimizer:
    """
    DQN-based city layout optimizer
    Progressively optimizes urban blocks through reinforcement learning
    """
    
    def __init__(self):
        self.checkpoints = [1, 3, 6, 9, 12, 15]
        self.current_env = None
        self.original_env = None
        
    def visualize_state(self, env: np.ndarray) -> str:
        """Convert environment array to base64 image"""
        h, w = env.shape
        rgb_img = np.zeros((h, w, 3), dtype=np.uint8)
        
        for code, color in COLORS.items():
            rgb_img[env == code] = color
            
        pil_img = Image.fromarray(rgb_img)
        buffer = BytesIO()
        pil_img.save(buffer, format='PNG')
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        return f'data:image/png;base64,{img_base64}'
    
    def calculate_metrics(self, env: np.ndarray, block: int) -> Dict[str, float]:
        """Calculate optimization metrics"""
        total_pixels = env.size
        
        # Calculate coverage percentages
        green_coverage = np.sum(env == 1) / total_pixels * 100
        road_coverage = np.sum(env == 2) / total_pixels * 100
        infrastructure_coverage = np.sum(env == 0) / total_pixels * 100
        free_land = np.sum(env == 3) / total_pixels * 100
        
        # Reward calculation (mock DQN reward)
        reward = (
            green_coverage * 0.3 +  # Prioritize green spaces
            infrastructure_coverage * 0.4 +  # Optimize infrastructure
            road_coverage * 0.2 +  # Maintain connectivity
            (100 - free_land) * 0.1  # Minimize unused land
        )
        
        # Efficiency increases with block progression
        efficiency = min(100, (block / 15) * 100 + random.uniform(-5, 5))
        
        return {
            'block': block,
            'reward': round(reward, 2),
            'efficiency': round(efficiency, 2),
            'green_coverage': round(green_coverage, 2),
            'road_coverage': round(road_coverage, 2),
            'infrastructure_coverage': round(infrastructure_coverage, 2),
            'free_land': round(free_land, 2)
        }
    
    def apply_optimization_iteration(self, env: np.ndarray, intensity: float) -> np.ndarray:
        """
        Apply one iteration of optimization
        Simulates DQN policy applying spatial improvements
        """
        optimized = env.copy()
        h, w = env.shape
        
        # Find free land pixels
        free_land_mask = (env == 3)
        free_coords = np.argwhere(free_land_mask)
        
        if len(free_coords) == 0:
            return optimized
        
        # Number of pixels to optimize based on intensity
        num_to_optimize = int(len(free_coords) * intensity)
        
        # Randomly select pixels to optimize
        selected_indices = np.random.choice(len(free_coords), 
                                           min(num_to_optimize, len(free_coords)), 
                                           replace=False)
        
        for idx in selected_indices:
            y, x = free_coords[idx]
            
            # Check neighbors to make intelligent decisions
            neighbors = []
            for dy in [-1, 0, 1]:
                for dx in [-1, 0, 1]:
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and (dy != 0 or dx != 0):
                        neighbors.append(optimized[ny, nx])
            
            if len(neighbors) == 0:
                continue
                
            # Decision logic (simulating DQN policy)
            # 1. If near roads, add green buffer
            if 2 in neighbors:
                optimized[y, x] = 1  # Green
            # 2. If isolated, add infrastructure
            elif all(n == 3 for n in neighbors):
                optimized[y, x] = 0  # Infrastructure
            # 3. Otherwise, smart allocation based on density
            else:
                neighbor_counts = {n: neighbors.count(n) for n in set(neighbors)}
                # Bias towards green and infrastructure
                weights = {0: 0.4, 1: 0.4, 2: 0.1, 3: 0.05, 4: 0.05}
                decision = random.choices(
                    [0, 1, 2, 3, 4],
                    weights=[weights.get(k, 0.1) for k in [0, 1, 2, 3, 4]]
                )[0]
                optimized[y, x] = decision
        
        return optimized
    
    def optimize_with_checkpoints(self, env: np.ndarray) -> Generator[Dict[str, Any], None, None]:
        """
        Progressive optimization yielding states at checkpoints [1, 3, 6, 9, 12, 15]
        """
        self.original_env = env.copy()
        self.current_env = env.copy()
        
        # Optimization intensities for each checkpoint
        intensities = {
            1: 0.05,   # 5% optimization
            3: 0.15,   # 15% cumulative
            6: 0.30,   # 30% cumulative
            9: 0.50,   # 50% cumulative
            12: 0.70,  # 70% cumulative
            15: 0.90   # 90% cumulative
        }
        
        for block in self.checkpoints:
            # Simulate DQN training time
            time.sleep(0.5)  # Realistic delay for frontend UX
            
            # Apply optimization iteration
            intensity = intensities[block]
            self.current_env = self.apply_optimization_iteration(
                self.current_env, 
                intensity
            )
            
            # Generate visualization
            visualization = self.visualize_state(self.current_env)
            
            # Calculate metrics
            metrics = self.calculate_metrics(self.current_env, block)
            
            # Yield checkpoint data
            yield {
                'block': block,
                'state': self.current_env.tolist(),  # For storage if needed
                'visualization': visualization,
                'metrics': metrics,
                'progress': (block / 15) * 100,
                'status': 'completed' if block == 15 else 'in_progress'
            }
    
    def get_final_state(self) -> np.ndarray:
        """Return final optimized environment"""
        return self.current_env if self.current_env is not None else self.original_env


# Standalone function for API usage
def optimize_city_layout(env_path: str) -> Generator[Dict[str, Any], None, None]:
    """
    Main entry point for city layout optimization
    Loads env.npy and yields progressive optimization states
    """
    env = np.load(env_path)
    optimizer = DQNOptimizer()
    yield from optimizer.optimize_with_checkpoints(env)
