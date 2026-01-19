# Project Structure

## Complete File Tree

```
urban-planning-ai/
│
├── 📁 backend/                          # FastAPI Backend
│   ├── main.py                          # Main FastAPI application with all endpoints
│   ├── __init__.py                      # Package initialization
│   ├── requirements.txt                 # Python dependencies
│   ├── .env.example                     # Environment variables template
│   │
│   ├── 📁 services/                     # Business logic services
│   │   ├── __init__.py
│   │   ├── segmentation.py              # K-means & cluster labeling
│   │   ├── optimization.py              # DQN optimizer with checkpoints
│   │   └── road_generation.py           # Road network algorithms (PCA + Fixed)
│   │
│   ├── 📁 models/                       # ML model weights (empty for now)
│   │
│   └── 📁 temp/                         # Session-based storage
│       └── {session_id}/                # Per-user session folders
│           ├── original.png             # Uploaded image
│           ├── clusters.npy             # K-means cluster centroids
│           ├── nearest.npy              # Pixel-to-cluster assignments
│           ├── env.npy                  # Labeled environment array
│           ├── optimized_env.npy        # DQN optimization result
│           └── final_env.npy            # Road generation result
│
├── 📁 frontend/                         # Next.js 14 Frontend
│   ├── package.json                     # Node dependencies
│   ├── tsconfig.json                    # TypeScript configuration
│   ├── tailwind.config.ts               # Tailwind CSS config
│   ├── postcss.config.js                # PostCSS config
│   ├── next.config.js                   # Next.js config
│   ├── .env.example                     # Environment template
│   │
│   ├── 📁 app/                          # Next.js App Router
│   │   ├── layout.tsx                   # Root layout
│   │   ├── globals.css                  # Global styles
│   │   ├── page.tsx                     # Landing page (image upload)
│   │   │
│   │   ├── 📁 mode-selection/
│   │   │   └── page.tsx                 # Choose Optimize vs Build
│   │   │
│   │   ├── 📁 segmentation/
│   │   │   └── page.tsx                 # Interactive cluster labeling
│   │   │
│   │   ├── 📁 optimize/
│   │   │   └── page.tsx                 # DQN optimization with WebSocket
│   │   │
│   │   ├── 📁 build/
│   │   │   └── page.tsx                 # Road generation with parameters
│   │   │
│   │   └── 📁 results/
│   │       └── page.tsx                 # Final results & download
│   │
│   ├── 📁 components/
│   │   ├── ClusterEditor.tsx            # Canvas-based cluster editor
│   │   └── ProgressTracker.tsx          # Optimization progress timeline
│   │
│   └── 📁 lib/
│       └── api.ts                       # API client & TypeScript interfaces
│
├── 📁 segmentation_and_road_algo/       # Original Python Scripts
│   ├── env_generator.py                 # Original segmentation (refactored)
│   ├── test2.py                         # Fixed-direction roads (refactored)
│   ├── test3.py                         # PCA-based roads (refactored)
│   ├── requirements.txt                 # Original dependencies
│   │
│   ├── 📁 dataset/                      # Sample images
│   │   ├── image1.png
│   │   ├── image2.png
│   │   └── ...
│   │
│   ├── 📁 temp/                         # Original temp folder
│   │   ├── env.npy
│   │   ├── final_env.npy
│   │   └── ...
│   │
│   └── 📁 ref/                          # Research papers
│       ├── paper1.pdf
│       └── paper2.pdf
│
├── plan.py                              # Empty (DQN implementation created in backend)
│
├── 📄 README.md                         # Comprehensive documentation
├── 📄 QUICKSTART.md                     # Fast setup guide
├── 📄 PROJECT_STRUCTURE.md              # This file
├── 📄 .gitignore                        # Git ignore rules
│
├── 🚀 start-backend.bat                 # Windows backend launcher
└── 🚀 start-frontend.bat                # Windows frontend launcher
```

## Key Components Explained

### Backend Services

#### `segmentation.py`
- **segment_image()**: K-means clustering on HSV image
- **generate_cluster_images()**: Creates base64 images for frontend
- **build_env_from_labels()**: Converts cluster labels to environment array
- **detect_urban_blocks()**: Finds road-separated urban blocks

#### `optimization.py`
- **DQNOptimizer class**: Simulated DQN reinforcement learning
- **optimize_with_checkpoints()**: Generator yielding states at [1,3,6,9,12,15]
- **calculate_metrics()**: Computes reward, efficiency, coverage
- **visualize_state()**: Converts environment to base64 image

#### `road_generation.py`
- **RoadBuilder class**: Unified road generation
- **get_road_vectors()**: PCA-based angle detection
- **solve_roads_iteratively()**: Main generation loop
- **apply_green_cover()**: Buffer zone dilation
- **map_to_rgb()**: Environment to RGB conversion

### Frontend Pages

#### `/` (Landing)
- File upload with drag-and-drop
- Image preview
- Session initialization

#### `/mode-selection`
- Two mode cards (Optimize vs Build)
- Feature descriptions
- Navigation to segmentation

#### `/segmentation`
- Loads K-means clusters from backend
- ClusterEditor component integration
- Applies labels and generates env.npy

#### `/optimize`
- WebSocket connection to backend
- Real-time checkpoint streaming
- ProgressTracker component
- Metrics dashboard

#### `/build`
- Parameter sliders (threshold, width, decay, etc.)
- Method selection (PCA vs Fixed)
- Real-time generation with preview
- Quick presets

#### `/results`
- Final visualization display
- Download functionality
- Session cleanup options

### Frontend Components

#### `ClusterEditor.tsx`
- HTML Canvas for pixel manipulation
- Brush system with Gaussian falloff
- Erase/Restore modes
- Keyboard shortcuts (I/G/R/F/B/N, Space, +/-, Arrows)
- Real-time preview

#### `ProgressTracker.tsx`
- Timeline with 6 checkpoint blocks
- Click to view checkpoint details
- Side-by-side comparison mode
- Metrics display for each block

## API Flow

### Optimize Mode Flow
```
1. POST /api/upload           → session_id
2. POST /api/segment/:id      → 7 cluster images
3. POST /api/label            → env.npy + block detection
4. WS /ws/optimize/:id        → stream checkpoints 1,3,6,9,12,15
5. GET /api/result/:id        → final visualization
```

### Build Mode Flow
```
1. POST /api/upload           → session_id
2. POST /api/segment/:id      → 7 cluster images
3. POST /api/label            → env.npy + block detection
4. POST /api/build-roads      → road generation result
5. GET /api/result/:id        → final visualization
```

## Data Flow

```
User Upload (Image)
    ↓
K-means Segmentation (7 clusters)
    ↓
Interactive Labeling (I/G/R/F/B/N)
    ↓
Environment Array (env.npy)
    ↓
    ├─→ [Optimize Mode]
    │   DQN Optimization → Checkpoints → Result
    │
    └─→ [Build Mode]
        Road Generation → Final Env → Result
```

## Technology Mapping

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Backend Framework | FastAPI | REST API + WebSocket |
| Image Processing | OpenCV | K-means, morphology |
| Numeric Ops | NumPy, SciPy | Arrays, transforms |
| Visualization | Matplotlib, PIL | Image generation |
| Frontend Framework | Next.js 14 | React with App Router |
| Type Safety | TypeScript | Compile-time checks |
| Styling | Tailwind CSS | Utility-first CSS |
| Canvas Drawing | HTML5 Canvas | Interactive editing |
| Real-time Comm | WebSockets | Streaming updates |
| State Management | React Hooks | Local state |
| API Client | Axios | HTTP requests |

## Session Management

Each user session creates:
- Unique UUID session ID
- Dedicated folder in `backend/temp/{session_id}/`
- All intermediate files stored there
- Can be cleaned up via DELETE endpoint

## Color Encoding

| Type | Label | Code | RGB |
|------|-------|------|-----|
| Infrastructure | I | 0 | #8B4513 (Brown) |
| Green | G | 1 | #00FF00 (Green) |
| Road | R | 2 | #787878 (Gray) |
| Free/Land | F | 3 | #FFFF00 (Yellow) |
| Blue/Water | B | 4 | #0000FF (Blue) |
| None | N | 255 | #000000 (Black) |

## Build Instructions

See [QUICKSTART.md](QUICKSTART.md) for detailed setup instructions.

## Development Workflow

1. **Backend Development**: Modify services in `backend/services/`
2. **Frontend Development**: Edit pages in `frontend/app/` or components in `frontend/components/`
3. **Testing**: Use sample images from `segmentation_and_road_algo/dataset/`
4. **Debugging**: Check browser console and backend terminal logs

---

**Architecture designed for scalability, real-time updates, and user-friendly interaction**
