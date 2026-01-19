from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Optional
import uuid
import os
import shutil
import cv2
import numpy as np
from pathlib import Path

# Import services
from services.segmentation import (
    segment_image, generate_cluster_images, build_env_from_labels,
    visualize_env, env_to_base64, detect_urban_blocks, blocks_to_base64
)
from services.optimization import optimize_city_layout
from services.road_generation import generate_roads

app = FastAPI(title="Urban Planning AI", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Session storage
TEMP_DIR = Path("temp")
TEMP_DIR.mkdir(exist_ok=True)

# ==================== MODELS ====================

class LabelRequest(BaseModel):
    session_id: str
    cluster_labels: Dict[str, str]  # cluster_id -> label ('I', 'G', 'R', 'F', 'B', 'N')

class RoadBuildRequest(BaseModel):
    session_id: str
    method: str  # 'pca' or 'fixed'
    threshold: int = 50
    start_width: int = 15
    decay: float = 0.6
    max_iters: int = 4
    green_width: int = 10

# ==================== HELPER FUNCTIONS ====================

def get_session_dir(session_id: str) -> Path:
    """Get or create session directory"""
    session_dir = TEMP_DIR / session_id
    session_dir.mkdir(exist_ok=True)
    return session_dir

def cleanup_session(session_id: str):
    """Remove session directory and files"""
    session_dir = TEMP_DIR / session_id
    if session_dir.exists():
        shutil.rmtree(session_dir)

# ==================== API ENDPOINTS ====================

@app.get("/")
async def root():
    return {"message": "Urban Planning AI API", "version": "1.0.0"}

@app.post("/api/upload")
async def upload_image(file: UploadFile = File(...)):
    """
    Upload satellite/map image and get session ID
    """
    try:
        # Generate unique session ID
        session_id = str(uuid.uuid4())
        session_dir = get_session_dir(session_id)
        
        # Save uploaded image
        image_path = session_dir / "original.png"
        with open(image_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Load and validate image
        img = cv2.imread(str(image_path))
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        h, w = img.shape[:2]
        
        return {
            "session_id": session_id,
            "image_size": {"width": w, "height": h},
            "message": "Image uploaded successfully"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/segment/{session_id}")
async def segment_clusters(session_id: str, num_clusters: int = 7):
    """
    Run K-means segmentation and return cluster images
    """
    try:
        session_dir = get_session_dir(session_id)
        image_path = session_dir / "original.png"
        
        if not image_path.exists():
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Load image
        img = cv2.imread(str(image_path))
        
        # Run segmentation
        clusters, nearest = segment_image(img, num_clusters)
        
        # Save segmentation data
        np.save(session_dir / "clusters.npy", clusters)
        np.save(session_dir / "nearest.npy", nearest)
        
        # Generate cluster images for frontend
        cluster_data = generate_cluster_images(img, clusters, nearest)
        
        return {
            "session_id": session_id,
            "num_clusters": num_clusters,
            "clusters": cluster_data
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/label")
async def apply_labels(request: LabelRequest):
    """
    Apply user labels to clusters and generate env.npy
    """
    try:
        session_dir = get_session_dir(request.session_id)
        
        # Load original image and segmentation data
        img_path = session_dir / "original.png"
        clusters_path = session_dir / "clusters.npy"
        nearest_path = session_dir / "nearest.npy"
        
        if not all([img_path.exists(), clusters_path.exists(), nearest_path.exists()]):
            raise HTTPException(status_code=404, detail="Segmentation data not found")
        
        img = cv2.imread(str(img_path))
        nearest = np.load(nearest_path)
        
        # Build environment array
        env = build_env_from_labels(img, nearest, request.cluster_labels)
        
        # Save env.npy
        env_path = session_dir / "env.npy"
        np.save(env_path, env)
        
        # Generate visualization
        env_vis = visualize_env(env)
        visualization = env_to_base64(env)
        
        # Detect urban blocks
        overlay, block_count = detect_urban_blocks(env_vis)
        blocks_vis = blocks_to_base64(overlay)
        
        return {
            "session_id": request.session_id,
            "env_visualization": visualization,
            "blocks_visualization": blocks_vis,
            "block_count": block_count,
            "message": "Environment generated successfully"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/blocks/{session_id}")
async def get_blocks(session_id: str):
    """
    Get urban block detection results
    """
    try:
        session_dir = get_session_dir(session_id)
        env_path = session_dir / "env.npy"
        
        if not env_path.exists():
            raise HTTPException(status_code=404, detail="Environment not found")
        
        env = np.load(env_path)
        env_vis = visualize_env(env)
        overlay, block_count = detect_urban_blocks(env_vis)
        blocks_vis = blocks_to_base64(overlay)
        
        return {
            "block_count": block_count,
            "visualization": blocks_vis
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws/optimize/{session_id}")
async def websocket_optimize(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for real-time DQN optimization
    Streams progressive updates at blocks [1, 3, 6, 9, 12, 15]
    """
    await websocket.accept()
    
    try:
        session_dir = get_session_dir(session_id)
        env_path = session_dir / "env.npy"
        
        if not env_path.exists():
            await websocket.send_json({"error": "Environment not found"})
            await websocket.close()
            return
        
        # Send start message
        await websocket.send_json({
            "status": "started",
            "message": "DQN optimization started"
        })
        
        # Run optimization and stream checkpoints
        for checkpoint in optimize_city_layout(str(env_path)):
            await websocket.send_json(checkpoint)
        
        # Save final optimized environment
        final_env = np.array(checkpoint['state'])
        np.save(session_dir / "optimized_env.npy", final_env)
        
        # Send completion message
        await websocket.send_json({
            "status": "completed",
            "message": "Optimization completed"
        })
    
    except WebSocketDisconnect:
        print(f"WebSocket disconnected for session {session_id}")
    except Exception as e:
        await websocket.send_json({"error": str(e)})
    finally:
        await websocket.close()

@app.post("/api/build-roads")
async def build_roads(request: RoadBuildRequest):
    """
    Generate road network with specified parameters
    """
    try:
        session_dir = get_session_dir(request.session_id)
        env_path = session_dir / "env.npy"
        
        if not env_path.exists():
            raise HTTPException(status_code=404, detail="Environment not found")
        
        # Build parameters dict
        params = {
            'threshold': request.threshold,
            'start_width': request.start_width,
            'decay': request.decay,
            'max_iters': request.max_iters,
            'green_width': request.green_width
        }
        
        # Generate roads
        result = generate_roads(str(env_path), request.method, params)
        
        # Save final environment
        final_env = np.array(result['final_env'])
        np.save(session_dir / "final_env.npy", final_env)
        
        return {
            "session_id": request.session_id,
            "method": request.method,
            "visualization": result['visualization'],
            "metrics": result['metrics']
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/result/{session_id}")
async def get_result(session_id: str):
    """
    Get final results (optimized or road-built environment)
    """
    try:
        session_dir = get_session_dir(session_id)
        
        # Check for optimized environment
        optimized_path = session_dir / "optimized_env.npy"
        final_path = session_dir / "final_env.npy"
        
        if optimized_path.exists():
            env = np.load(optimized_path)
            mode = "optimize"
        elif final_path.exists():
            env = np.load(final_path)
            mode = "build"
        else:
            raise HTTPException(status_code=404, detail="No results found")
        
        visualization = env_to_base64(env)
        
        return {
            "session_id": session_id,
            "mode": mode,
            "visualization": visualization
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/session/{session_id}")
async def delete_session(session_id: str):
    """
    Cleanup session files
    """
    try:
        cleanup_session(session_id)
        return {"message": f"Session {session_id} deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==================== STARTUP/SHUTDOWN ====================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Urban Planning AI Backend is running"
    }

if __name__ == "__main__":
    import uvicorn
    print("Urban Planning AI Backend Starting...")
    print("Temp directory:", TEMP_DIR.absolute())
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
