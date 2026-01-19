'use client';

import { useEffect, useRef, useState } from 'react';

interface ClusterEditorProps {
  clusters: Array<{
    cluster_id: number;
    image: string;
  }>;
  onComplete: (labels: Record<string, string>) => void;
}

const LABELS = {
  I: { name: 'Infrastructure', color: '#8B4513', key: 'I' },
  G: { name: 'Green', color: '#00FF00', key: 'G' },
  R: { name: 'Road', color: '#787878', key: 'R' },
  F: { name: 'Free/Land', color: '#FFFF00', key: 'F' },
  B: { name: 'Blue/Water', color: '#0000FF', key: 'B' },
  N: { name: 'None', color: '#000000', key: 'N' },
};

export default function ClusterEditor({ clusters, onComplete }: ClusterEditorProps) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [clusterLabels, setClusterLabels] = useState<Record<string, string>>({});
  const [brushSize, setBrushSize] = useState(18);
  const [eraseMode, setEraseMode] = useState(true);
  const [isDrawing, setIsDrawing] = useState(false);
  
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const originalImagesRef = useRef<HTMLImageElement[]>([]);
  const modifiedImagesRef = useRef<ImageData[]>([]);
  const [imagesLoaded, setImagesLoaded] = useState(false);

  // Load all cluster images
  useEffect(() => {
    const loadImages = async () => {
      const images = await Promise.all(
        clusters.map((cluster) => {
          return new Promise<HTMLImageElement>((resolve) => {
            const img = new Image();
            img.onload = () => resolve(img);
            img.src = cluster.image;
          });
        })
      );
      originalImagesRef.current = images;
      
      // Initialize modified images as copies
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d')!;
      canvas.width = images[0].width;
      canvas.height = images[0].height;
      
      modifiedImagesRef.current = images.map((img) => {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        ctx.drawImage(img, 0, 0);
        return ctx.getImageData(0, 0, canvas.width, canvas.height);
      });
      
      setImagesLoaded(true);
    };
    
    loadImages();
  }, [clusters]);

  // Draw current cluster on canvas
  useEffect(() => {
    if (!imagesLoaded || !canvasRef.current) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d')!;
    
    const img = originalImagesRef.current[currentIndex];
    canvas.width = img.width;
    canvas.height = img.height;
    
    // Draw modified version
    ctx.putImageData(modifiedImagesRef.current[currentIndex], 0, 0);
  }, [currentIndex, imagesLoaded]);

  const applyBrush = (x: number, y: number) => {
    if (!canvasRef.current) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d')!;
    const imageData = modifiedImagesRef.current[currentIndex];
    const originalImg = originalImagesRef.current[currentIndex];
    
    // Create temporary canvas for original image
    const tempCanvas = document.createElement('canvas');
    const tempCtx = tempCanvas.getContext('2d')!;
    tempCanvas.width = canvas.width;
    tempCanvas.height = canvas.height;
    tempCtx.drawImage(originalImg, 0, 0);
    const originalData = tempCtx.getImageData(0, 0, canvas.width, canvas.height);

    const radius = brushSize;
    
    for (let dy = -radius; dy <= radius; dy++) {
      for (let dx = -radius; dx <= radius; dx++) {
        const distance = Math.sqrt(dx * dx + dy * dy);
        if (distance > radius) continue;

        const px = x + dx;
        const py = y + dy;
        
        if (px < 0 || px >= canvas.width || py < 0 || py >= canvas.height) continue;

        const idx = (py * canvas.width + px) * 4;
        
        // Gaussian-like falloff
        const strength = Math.exp(-(distance * distance) / (2 * (radius / 3) ** 2));

        if (eraseMode) {
          // Erase: fade to black
          imageData.data[idx] *= (1 - strength);
          imageData.data[idx + 1] *= (1 - strength);
          imageData.data[idx + 2] *= (1 - strength);
        } else {
          // Restore: blend with original
          imageData.data[idx] = imageData.data[idx] * (1 - strength) + originalData.data[idx] * strength;
          imageData.data[idx + 1] = imageData.data[idx + 1] * (1 - strength) + originalData.data[idx + 1] * strength;
          imageData.data[idx + 2] = imageData.data[idx + 2] * (1 - strength) + originalData.data[idx + 2] * strength;
        }
      }
    }

    modifiedImagesRef.current[currentIndex] = imageData;
    ctx.putImageData(imageData, 0, 0);
  };

  const handleMouseDown = (e: React.MouseEvent<HTMLCanvasElement>) => {
    setIsDrawing(true);
    const rect = canvasRef.current!.getBoundingClientRect();
    const x = Math.floor((e.clientX - rect.left) * (canvasRef.current!.width / rect.width));
    const y = Math.floor((e.clientY - rect.top) * (canvasRef.current!.height / rect.height));
    applyBrush(x, y);
  };

  const handleMouseMove = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!isDrawing) return;
    const rect = canvasRef.current!.getBoundingClientRect();
    const x = Math.floor((e.clientX - rect.left) * (canvasRef.current!.width / rect.width));
    const y = Math.floor((e.clientY - rect.top) * (canvasRef.current!.height / rect.height));
    applyBrush(x, y);
  };

  const handleMouseUp = () => {
    setIsDrawing(false);
  };

  const handleLabelSelect = (label: string) => {
    setClusterLabels({
      ...clusterLabels,
      [currentIndex.toString()]: label,
    });
  };

  const handleNext = () => {
    if (currentIndex < clusters.length - 1) {
      setCurrentIndex(currentIndex + 1);
    }
  };

  const handlePrevious = () => {
    if (currentIndex > 0) {
      setCurrentIndex(currentIndex - 1);
    }
  };

  const handleComplete = () => {
    // Check if all clusters are labeled
    const allLabeled = clusters.every((_, idx) => clusterLabels[idx.toString()]);
    if (!allLabeled) {
      alert('Please label all clusters before continuing');
      return;
    }
    onComplete(clusterLabels);
  };

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyPress = (e: KeyboardEvent) => {
      const key = e.key.toLowerCase();
      
      // Label shortcuts
      if (key === 'i') handleLabelSelect('I');
      else if (key === 'g') handleLabelSelect('G');
      else if (key === 'r') handleLabelSelect('R');
      else if (key === 'f') handleLabelSelect('F');
      else if (key === 'b') handleLabelSelect('B');
      else if (key === 'n') handleLabelSelect('N');
      
      // Mode toggle
      else if (key === ' ') {
        e.preventDefault();
        setEraseMode(!eraseMode);
      }
      
      // Brush size
      else if (key === '+' || key === '=') {
        setBrushSize(Math.min(80, brushSize + 2));
      } else if (key === '-') {
        setBrushSize(Math.max(4, brushSize - 2));
      }
      
      // Navigation
      else if (e.key === 'ArrowLeft') handlePrevious();
      else if (e.key === 'ArrowRight') handleNext();
    };

    window.addEventListener('keydown', handleKeyPress);
    return () => window.removeEventListener('keydown', handleKeyPress);
  }, [brushSize, eraseMode, currentIndex, clusterLabels]);

  if (!imagesLoaded) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg text-gray-600">Loading clusters...</div>
      </div>
    );
  }

  const currentLabel = clusterLabels[currentIndex.toString()];

  return (
    <div className="bg-white rounded-xl shadow-lg p-6">
      {/* Header */}
      <div className="mb-4">
        <div className="flex justify-between items-center mb-2">
          <h2 className="text-2xl font-bold text-gray-800">
            Cluster {currentIndex + 1} of {clusters.length}
          </h2>
          <div className="text-sm text-gray-600">
            Current Label: {currentLabel ? (
              <span className="font-bold" style={{ color: LABELS[currentLabel as keyof typeof LABELS].color }}>
                {LABELS[currentLabel as keyof typeof LABELS].name}
              </span>
            ) : (
              <span className="text-red-500">UNASSIGNED</span>
            )}
          </div>
        </div>
        <div className="text-sm text-gray-600">
          Mode: <span className="font-semibold">{eraseMode ? 'Erase' : 'Restore'}</span> | 
          Brush Size: <span className="font-semibold">{brushSize}</span>
        </div>
      </div>

      {/* Canvas */}
      <div className="mb-4 border-2 border-gray-300 rounded-lg overflow-hidden">
        <canvas
          ref={canvasRef}
          onMouseDown={handleMouseDown}
          onMouseMove={handleMouseMove}
          onMouseUp={handleMouseUp}
          onMouseLeave={handleMouseUp}
          className="w-full cursor-crosshair"
          style={{ imageRendering: 'pixelated' }}
        />
      </div>

      {/* Label Selection */}
      <div className="mb-4">
        <h3 className="text-sm font-semibold text-gray-700 mb-2">
          Assign Label (Click or Press Key):
        </h3>
        <div className="grid grid-cols-3 gap-2">
          {Object.entries(LABELS).map(([key, label]) => (
            <button
              key={key}
              onClick={() => handleLabelSelect(key)}
              className={`p-3 rounded-lg border-2 transition-all ${
                currentLabel === key
                  ? 'border-indigo-500 bg-indigo-50'
                  : 'border-gray-300 hover:border-gray-400'
              }`}
            >
              <div className="flex items-center gap-2">
                <div
                  className="w-6 h-6 rounded"
                  style={{ backgroundColor: label.color }}
                />
                <div className="text-left flex-1">
                  <div className="font-medium text-sm">{label.name}</div>
                  <div className="text-xs text-gray-500">Press {key}</div>
                </div>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Controls */}
      <div className="mb-4 grid grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Brush Size: {brushSize}
          </label>
          <input
            type="range"
            min="4"
            max="80"
            value={brushSize}
            onChange={(e) => setBrushSize(Number(e.target.value))}
            className="w-full"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Mode</label>
          <button
            onClick={() => setEraseMode(!eraseMode)}
            className="w-full px-4 py-2 bg-gray-200 hover:bg-gray-300 rounded-lg font-medium"
          >
            {eraseMode ? '🗑️ Erase' : '🔄 Restore'}
          </button>
        </div>
      </div>

      {/* Navigation */}
      <div className="flex gap-2">
        <button
          onClick={handlePrevious}
          disabled={currentIndex === 0}
          className="flex-1 px-4 py-2 bg-gray-200 hover:bg-gray-300 disabled:bg-gray-100 disabled:cursor-not-allowed rounded-lg font-medium"
        >
          ← Previous
        </button>
        <button
          onClick={handleNext}
          disabled={currentIndex === clusters.length - 1}
          className="flex-1 px-4 py-2 bg-gray-200 hover:bg-gray-300 disabled:bg-gray-100 disabled:cursor-not-allowed rounded-lg font-medium"
        >
          Next →
        </button>
      </div>

      {/* Complete Button */}
      {currentIndex === clusters.length - 1 && (
        <button
          onClick={handleComplete}
          className="w-full mt-4 px-6 py-3 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700"
        >
          Complete Labeling & Generate Environment
        </button>
      )}

      {/* Keyboard Shortcuts Help */}
      <div className="mt-4 p-3 bg-gray-50 rounded-lg text-xs text-gray-600">
        <strong>Keyboard Shortcuts:</strong> I/G/R/F/B/N (labels) | Space (toggle mode) | +/- (brush size) | ← → (navigate)
      </div>
    </div>
  );
}
