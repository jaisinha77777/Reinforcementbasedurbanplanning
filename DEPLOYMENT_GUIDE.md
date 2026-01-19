# Deployment Guide

## 🎯 Production Deployment

### Backend Deployment

#### Option 1: Docker (Recommended)

Create `backend/Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
cd backend
docker build -t urban-planning-backend .
docker run -p 8000:8000 -v $(pwd)/temp:/app/temp urban-planning-backend
```

#### Option 2: Cloud Platform (Heroku, Railway, Render)

1. Add `Procfile`:
```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

2. Deploy:
```bash
git init
git add .
git commit -m "Initial commit"
heroku create urban-planning-api
git push heroku main
```

#### Option 3: VPS (DigitalOcean, AWS EC2)

```bash
# On server
sudo apt update
sudo apt install python3-pip python3-venv nginx

cd /var/www/urban-planning-backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Use supervisor or systemd to keep running
sudo nano /etc/systemd/system/urban-planning.service
```

Service file:
```ini
[Unit]
Description=Urban Planning AI Backend
After=network.target

[Service]
User=www-data
WorkingDirectory=/var/www/urban-planning-backend
Environment="PATH=/var/www/urban-planning-backend/venv/bin"
ExecStart=/var/www/urban-planning-backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000

[Install]
WantedBy=multi-user.target
```

### Frontend Deployment

#### Option 1: Vercel (Recommended for Next.js)

```bash
cd frontend
npm install -g vercel
vercel
```

Set environment variable in Vercel dashboard:
```
NEXT_PUBLIC_API_URL=https://your-backend-url.com
```

#### Option 2: Netlify

1. Build command: `npm run build`
2. Publish directory: `.next`
3. Environment variables: `NEXT_PUBLIC_API_URL`

#### Option 3: Static Export + CDN

```bash
# frontend/next.config.js
module.exports = {
  output: 'export',
  images: { unoptimized: true }
}

npm run build
# Upload 'out' folder to S3, Cloudflare Pages, etc.
```

### Environment Variables

#### Backend (`.env`)
```env
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=https://your-frontend.vercel.app
MAX_UPLOAD_SIZE=10485760  # 10MB
```

#### Frontend (`.env.production`)
```env
NEXT_PUBLIC_API_URL=https://your-backend.herokuapp.com
```

## 🔐 Security Considerations

### Backend

1. **Rate Limiting**:
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/upload")
@limiter.limit("5/minute")
async def upload_image(...):
    ...
```

2. **File Validation**:
```python
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

def validate_image(file):
    # Check extension
    # Check file size
    # Verify it's actually an image
```

3. **Session Cleanup**:
```python
from apscheduler.schedulers.background import BackgroundScheduler

def cleanup_old_sessions():
    # Delete sessions older than 24 hours
    pass

scheduler = BackgroundScheduler()
scheduler.add_job(cleanup_old_sessions, 'interval', hours=1)
scheduler.start()
```

### Frontend

1. **Input Sanitization**: Already handled by React
2. **HTTPS Only**: Configure in production
3. **CSP Headers**: Add to `next.config.js`

## 📊 Monitoring

### Backend Monitoring

```python
import logging
from prometheus_client import Counter, Histogram

# Metrics
upload_counter = Counter('uploads_total', 'Total uploads')
processing_time = Histogram('processing_seconds', 'Processing time')

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.post("/api/upload")
async def upload_image(...):
    upload_counter.inc()
    with processing_time.time():
        # Process
        logger.info(f"Processed upload for session {session_id}")
```

### Frontend Analytics

```typescript
// Google Analytics, Plausible, etc.
import { useEffect } from 'react';

export function trackPageView(url: string) {
  if (window.gtag) {
    window.gtag('config', 'GA_ID', {
      page_path: url,
    });
  }
}
```

## 🚀 Performance Optimization

### Backend

1. **Caching**: Use Redis for cluster data
2. **Background Tasks**: Use Celery for long-running optimizations
3. **CDN**: Serve static visualizations via CDN

### Frontend

1. **Image Optimization**: Use Next.js Image component
2. **Code Splitting**: Already handled by Next.js
3. **Lazy Loading**: Load components on demand

## 🧪 Testing

### Backend Tests

```python
# test_main.py
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_upload():
    with open("test_image.png", "rb") as f:
        response = client.post(
            "/api/upload",
            files={"file": ("test.png", f, "image/png")}
        )
    assert response.status_code == 200
    assert "session_id" in response.json()
```

### Frontend Tests

```typescript
// ClusterEditor.test.tsx
import { render, screen } from '@testing-library/react';
import ClusterEditor from '@/components/ClusterEditor';

test('renders cluster editor', () => {
  render(<ClusterEditor clusters={[]} onComplete={() => {}} />);
  expect(screen.getByText(/cluster/i)).toBeInTheDocument();
});
```

## 📦 Backup Strategy

### Session Data
```bash
# Backup script
#!/bin/bash
DATE=$(date +%Y%m%d)
tar -czf backup-$DATE.tar.gz backend/temp/
aws s3 cp backup-$DATE.tar.gz s3://backups/urban-planning/
```

### Database (if added)
```bash
pg_dump urban_planning > backup.sql
```

## 🔄 CI/CD Pipeline

### GitHub Actions Example

```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Heroku
        uses: akhileshns/heroku-deploy@v3.12.12
        with:
          heroku_api_key: ${{secrets.HEROKU_API_KEY}}
          heroku_app_name: "urban-planning-api"
          heroku_email: "your@email.com"

  frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Deploy to Vercel
        uses: amondnet/vercel-action@v20
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.ORG_ID }}
          vercel-project-id: ${{ secrets.PROJECT_ID }}
```

## 🌐 Domain Setup

1. **Backend**: `api.urbanplanning.ai`
2. **Frontend**: `urbanplanning.ai`

Configure CORS in backend:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://urbanplanning.ai"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 📈 Scaling

### Horizontal Scaling

1. **Load Balancer**: Nginx, AWS ALB
2. **Multiple Backend Instances**: Share temp storage via S3/NFS
3. **WebSocket Scaling**: Use Redis pub/sub

### Vertical Scaling

1. **Increase server resources** for CPU-intensive operations
2. **GPU support** for actual DQN if implemented

## 🛠️ Maintenance

### Regular Tasks

- Clean old sessions (daily)
- Monitor disk usage (temp folder)
- Update dependencies (monthly)
- Review logs for errors (weekly)
- Backup important data (daily)

### Health Checks

```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "temp_dir_size": get_dir_size("temp"),
        "active_sessions": count_sessions()
    }
```

---

**Ready for production deployment! 🚀**
