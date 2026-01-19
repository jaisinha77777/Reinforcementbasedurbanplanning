# Quick Start Guide

## 🚀 Fast Setup (Windows)

### Automated Setup

1. **Start Backend** (in one terminal):
   ```bash
   start-backend.bat
   ```
   - Creates virtual environment
   - Installs Python dependencies
   - Starts FastAPI server at http://localhost:8000

2. **Start Frontend** (in another terminal):
   ```bash
   start-frontend.bat
   ```
   - Installs npm dependencies
   - Creates .env.local
   - Starts Next.js at http://localhost:3000

3. **Open Browser**:
   - Navigate to http://localhost:3000
   - Upload your satellite/map image
   - Follow the workflow!

### Manual Setup

#### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
python main.py
```

#### Frontend
```bash
cd frontend
npm install
echo NEXT_PUBLIC_API_URL=http://localhost:8000 > .env.local
npm run dev
```

## 📝 First-Time Workflow

1. **Upload Image** (Landing Page)
   - Select a satellite or map image
   - Click "Upload & Continue"

2. **Choose Mode** (Mode Selection)
   - **Optimize**: For existing cities
   - **Build**: For new development

3. **Label Clusters** (Segmentation)
   - K-means automatically segments into 7 clusters
   - Use brush tool to refine each cluster
   - Assign labels: I, G, R, F, B, N
   - Tips:
     - Press Space to toggle Erase/Restore
     - Use +/- to adjust brush size
     - Arrow keys to navigate clusters

4. **Process**
   - **Optimize Mode**: Watch real-time DQN optimization
   - **Build Mode**: Adjust parameters and generate roads

5. **View Results**
   - Download final image
   - Start new project or adjust parameters

## 🎯 Sample Workflow

### Example 1: Optimize Existing City
```
1. Upload: Urban satellite image with buildings
2. Mode: Choose "Optimize Existing City Layouts"
3. Label:
   - Cluster 0 → I (buildings/brown areas)
   - Cluster 1 → G (parks/green areas)
   - Cluster 2 → R (roads/gray areas)
   - Cluster 3 → F (empty lots/yellow)
   - Cluster 4 → B (river/blue)
   - Cluster 5-6 → N (ignore)
4. Optimize: Watch 15-block progression
5. Results: Download optimized layout
```

### Example 2: Build New Road Network
```
1. Upload: Empty land satellite image
2. Mode: Choose "Build From Ground Up"
3. Label:
   - Most clusters → F (free land)
   - Any existing features → appropriate labels
4. Build:
   - Method: PCA (or Fixed for grid layout)
   - Threshold: 50 (balanced)
   - Start Width: 15 (medium roads)
   - Iterations: 4 (moderate density)
   - Green Width: 10 (good coverage)
5. Generate & download
```

## 🔍 Troubleshooting

### Backend Issues
- **Port 8000 in use**: Change port in `backend/main.py`
- **Module not found**: Activate venv and run `pip install -r requirements.txt`
- **Image upload fails**: Check file size < 10MB

### Frontend Issues
- **API connection error**: Ensure backend is running at port 8000
- **Build errors**: Delete `node_modules` and `.next`, then `npm install`
- **WebSocket not connecting**: Check firewall settings

### General Tips
- Use Chrome/Firefox for best compatibility
- Recommended image size: 500x500 to 2000x2000 pixels
- Clear session: Delete `backend/temp/{session_id}` folder

## 📊 Parameter Guide (Build Mode)

| Parameter | Low | Medium | High | Effect |
|-----------|-----|--------|------|--------|
| Threshold | 30 | 50 | 80 | Lower = more roads |
| Start Width | 8 | 15 | 24 | Road thickness |
| Decay | 0.4 | 0.6 | 0.8 | Secondary road width |
| Iterations | 2 | 4 | 6 | Network density |
| Green Width | 3 | 10 | 20 | Buffer zone size |

## 🎨 Best Practices

1. **Image Quality**: Use high-contrast images for better segmentation
2. **Cluster Labeling**: Take time to accurately label each cluster
3. **Brush Refinement**: Fine-tune boundaries in Restore mode
4. **Parameter Testing**: Try different presets in Build mode
5. **Save Results**: Download images before starting new session

## 📁 Sample Images

Sample images are located in:
```
segmentation_and_road_algo/dataset/
├── image1.png
├── image2.png
├── ...
└── image9.png
```

Try these to see the tool in action!

## 🆘 Need Help?

- Check the main [README.md](README.md) for detailed documentation
- Review API endpoints in the backend code
- Inspect browser console for debugging
- Check backend terminal for server logs

---

**Happy Planning! 🏙️**
