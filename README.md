# 🏙️ Urban Planning AI

A full-stack AI-powered urban planning tool that provides two modes:
1. **Optimize Existing City Layouts** - Uses DQN reinforcement learning to optimize semi-built urban areas
2. **Build From Ground Up** - Generates road networks and greenery for undeveloped land

## 🌟 Features

### Image Segmentation Pipeline
- K-means clustering to segment satellite/map images into 7 clusters
- Interactive web-based cluster editor with brush tools
- Keyboard shortcuts for efficient labeling (I/G/R/F/B/N keys)
- Real-time visualization of labeled environment
- Automatic urban block detection

### Mode 1: Optimize City Layouts (DQN)
- Deep Q-Network reinforcement learning for spatial optimization
- Progressive optimization through checkpoints: 1 → 3 → 6 → 9 → 12 → 15 blocks
- Real-time WebSocket streaming of intermediate states
- Timeline scrubber with all checkpoints
- Side-by-side comparison of different optimization stages
- Comprehensive metrics dashboard (reward, efficiency, coverage)

### Mode 2: Build From Ground Up (Road Generation)
- Two algorithmic approaches:
  - **PCA-based**: Aligns with existing road angles via eigenvector analysis
  - **Fixed**: Uses 4 cardinal directions for road growth
- Iterative road network generation from isolated land regions
- Automatic green buffer zones around roads
- Customizable parameters:
  - Distance threshold (30-80)
  - Initial road width (8-24 pixels)
  - Width decay factor (0.4-0.8)
  - Growth iterations (2-6)
  - Green buffer width (3-20 pixels)
- Real-time parameter adjustment and regeneration

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **OpenCV** - Image processing and segmentation
- **NumPy & SciPy** - Numerical operations and distance transforms
- **Matplotlib** - Visualization generation
- **WebSockets** - Real-time optimization streaming

### Frontend
- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe development
- **Tailwind CSS** - Utility-first styling
- **HTML Canvas API** - Interactive cluster editing

## 📁 Project Structure

```
urban-planning-ai/
├── backend/
│   ├── main.py                    # FastAPI application
│   ├── services/
│   │   ├── segmentation.py        # K-means & cluster editing
│   │   ├── optimization.py        # DQN optimizer
│   │   └── road_generation.py     # Road network algorithms
│   ├── models/                    # DQN model weights (if any)
│   ├── temp/                      # Session-based file storage
│   └── requirements.txt
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx               # Landing page with upload
│   │   ├── mode-selection/        # Choose optimize vs build
│   │   ├── segmentation/          # Interactive cluster labeling
│   │   ├── optimize/              # DQN visualization
│   │   ├── build/                 # Road generation UI
│   │   └── results/               # Final results display
│   ├── components/
│   │   ├── ClusterEditor.tsx      # Canvas-based editor
│   │   └── ProgressTracker.tsx    # Optimization timeline
│   ├── lib/
│   │   └── api.ts                 # API client functions
│   └── package.json
│
├── segmentation_and_road_algo/    # Original Python scripts
│   ├── env_generator.py           # Source for segmentation service
│   ├── test2.py                   # Fixed-direction algorithm
│   ├── test3.py                   # PCA-based algorithm
│   └── dataset/                   # Sample images
│
└── README.md
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Node.js 18+
- npm or yarn

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create and activate virtual environment:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the FastAPI server:
```bash
python main.py
```

The backend will start at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Create `.env.local` file:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

4. Run the development server:
```bash
npm run dev
```

The frontend will start at `http://localhost:3000`

## 📖 Usage Guide

### Step 1: Upload Image
1. Visit `http://localhost:3000`
2. Upload a satellite or map image (PNG/JPG)
3. Click "Upload & Continue"

### Step 2: Choose Mode
Select your planning approach:
- **Optimize Existing City Layouts**: For semi-built areas with infrastructure
- **Build From Ground Up**: For undeveloped land

### Step 3: Label Clusters
1. The image will be segmented into 7 clusters using K-means
2. For each cluster:
   - Use the brush tool to refine boundaries (Erase/Restore mode)
   - Assign a label: I (Infrastructure), G (Green), R (Road), F (Free/Land), B (Blue/Water), N (None)
   - Use keyboard shortcuts for faster labeling
3. Navigate between clusters using arrow buttons or arrow keys
4. Complete all clusters to proceed

**Keyboard Shortcuts:**
- `I/G/R/F/B/N` - Assign labels
- `Space` - Toggle erase/restore mode
- `+/-` - Adjust brush size
- `←/→` - Navigate clusters

### Step 4A: Optimize (if chosen)
1. WebSocket connection establishes real-time updates
2. Watch optimization progress through blocks 1, 3, 6, 9, 12, 15
3. View metrics for each checkpoint
4. Compare different stages side-by-side
5. Download final optimized layout

### Step 4B: Build Roads (if chosen)
1. Select generation method (PCA or Fixed)
2. Adjust parameters using sliders:
   - Distance threshold
   - Initial road width
   - Width decay
   - Growth iterations
   - Green buffer width
3. Click "Generate Road Network"
4. Review results and metrics
5. Regenerate with different parameters or proceed to results

### Step 5: View & Download Results
1. See final visualization with legend
2. Download high-resolution PNG
3. Start a new project or return to previous steps

## 🎨 Color Coding

| Color | Code | Meaning |
|-------|------|---------|
| Brown (#8B4513) | 0 | Infrastructure / Buildings |
| Green (#00FF00) | 1 | Green Spaces / Parks |
| Gray (#787878) | 2 | Roads / Pathways |
| Yellow (#FFFF00) | 3 | Free Land / Undeveloped |
| Blue (#0000FF) | 4 | Water Bodies |
| Black (#000000) | 255 | None / Ignored |

## 🔧 API Endpoints

### REST Endpoints
- `POST /api/upload` - Upload image, get session ID
- `POST /api/segment/{session_id}` - Run K-means segmentation
- `POST /api/label` - Apply cluster labels, generate env.npy
- `GET /api/blocks/{session_id}` - Get urban block detection
- `POST /api/build-roads` - Generate road network
- `GET /api/result/{session_id}` - Get final results
- `DELETE /api/session/{session_id}` - Cleanup session

### WebSocket
- `WS /ws/optimize/{session_id}` - Real-time optimization updates

## 🧪 Algorithm Details

### K-Means Segmentation
- Converts image to HSV color space
- Gaussian blur preprocessing
- 10 iterations with convergence check
- Outputs 7 distinct clusters

### DQN Optimization (Mock Implementation)
- Progressive optimization through 15 blocks
- Simulates reinforcement learning policy
- Applies spatial improvements based on neighbor analysis
- Yields checkpoints at blocks [1, 3, 6, 9, 12, 15]

### Road Generation
**PCA-Based Method:**
1. Detects existing road angles using Principal Component Analysis
2. Extracts eigenvectors from road pixel coordinates
3. Grows roads along detected angles
4. Better for areas with some existing infrastructure

**Fixed-Direction Method:**
1. Uses 4 cardinal directions (N, S, E, W)
2. Grows roads in straight lines
3. Simpler, faster approach
4. Better for completely undeveloped areas

**Both Methods:**
- Use distance transform to find isolated regions
- Seed roads from region centroids
- Iteratively grow with width decay
- Apply green buffer zones via binary dilation

## 🌐 Session Management

- Each user workflow gets a unique session ID (UUID)
- All files stored in `backend/temp/{session_id}/`
- Files: `original.png`, `clusters.npy`, `nearest.npy`, `env.npy`, `optimized_env.npy`, `final_env.npy`
- Sessions can be cleaned up via API or manually

## 🤝 Contributing

This is a demonstration project showcasing:
- Full-stack ML application architecture
- Real-time WebSocket communication
- Interactive canvas-based editing
- Session-based file management
- Progressive enhancement with checkpoints

## 📝 License

MIT License - Feel free to use for educational purposes

## 🙏 Acknowledgments

- Original algorithms from urban planning research papers
- K-means implementation inspired by OpenCV
- DQN concept from DeepMind's reinforcement learning work
- PCA-based road alignment from computer vision research

## 📧 Support

For issues or questions, please create an issue in the repository.

---

**Built with ❤️ for urban planning and AI enthusiasts**
