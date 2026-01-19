'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { segmentImage, applyLabels, ClusterData } from '@/lib/api';
import ClusterEditor from '@/components/ClusterEditor';

export default function Segmentation() {
  const router = useRouter();
  const [sessionId, setSessionId] = useState<string>('');
  const [mode, setMode] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [segmenting, setSegmenting] = useState(false);
  const [applying, setApplying] = useState(false);
  const [clusters, setClusters] = useState<ClusterData[]>([]);
  const [error, setError] = useState<string>('');

  useEffect(() => {
    const storedSessionId = sessionStorage.getItem('session_id');
    const storedMode = sessionStorage.getItem('mode');
    
    if (!storedSessionId || !storedMode) {
      router.push('/');
      return;
    }

    setSessionId(storedSessionId);
    setMode(storedMode);
    
    // Run segmentation
    runSegmentation(storedSessionId);
  }, [router]);

  const runSegmentation = async (sid: string) => {
    setSegmenting(true);
    setError('');

    try {
      const result = await segmentImage(sid, 7);
      setClusters(result.clusters);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Segmentation failed');
    } finally {
      setSegmenting(false);
      setLoading(false);
    }
  };

  const handleLabelsComplete = async (labels: Record<string, string>) => {
    setApplying(true);
    setError('');

    try {
      await applyLabels(sessionId, labels);
      
      // Navigate based on mode
      if (mode === 'optimize') {
        router.push('/optimize');
      } else {
        router.push('/build');
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to apply labels');
      setApplying(false);
    }
  };

  if (loading || segmenting) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-indigo-600 mb-4"></div>
          <h2 className="text-2xl font-bold text-gray-800 mb-2">
            Running K-Means Segmentation...
          </h2>
          <p className="text-gray-600">
            Analyzing image and clustering pixels into 7 groups
          </p>
        </div>
      </div>
    );
  }

  if (applying) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-indigo-600 mb-4"></div>
          <h2 className="text-2xl font-bold text-gray-800 mb-2">
            Generating Environment...
          </h2>
          <p className="text-gray-600">
            Building environment array and detecting urban blocks
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2">
            Interactive Cluster Labeling
          </h1>
          <p className="text-lg text-gray-600">
            Label each cluster by type. Use brush to refine cluster boundaries.
          </p>
        </div>

        {/* Error */}
        {error && (
          <div className="max-w-4xl mx-auto mb-4 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-600">{error}</p>
          </div>
        )}

        {/* Cluster Editor */}
        <div className="max-w-4xl mx-auto">
          {clusters.length > 0 && (
            <ClusterEditor
              clusters={clusters}
              onComplete={handleLabelsComplete}
            />
          )}
        </div>

        {/* Instructions */}
        <div className="max-w-4xl mx-auto mt-8 bg-white rounded-xl shadow-lg p-6">
          <h3 className="text-xl font-bold text-gray-800 mb-4">Instructions</h3>
          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-semibold text-gray-700 mb-2">Cluster Labels:</h4>
              <ul className="space-y-1 text-sm text-gray-600">
                <li><strong>I - Infrastructure:</strong> Buildings, structures</li>
                <li><strong>G - Green:</strong> Parks, vegetation, green spaces</li>
                <li><strong>R - Road:</strong> Existing roads, pathways</li>
                <li><strong>F - Free/Land:</strong> Empty land, undeveloped areas</li>
                <li><strong>B - Blue/Water:</strong> Rivers, lakes, water bodies</li>
                <li><strong>N - None:</strong> Ignore this cluster</li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold text-gray-700 mb-2">How to Use:</h4>
              <ol className="space-y-1 text-sm text-gray-600 list-decimal list-inside">
                <li>Click on cluster image to draw/erase pixels</li>
                <li>Use <strong>Erase mode</strong> to remove unwanted pixels</li>
                <li>Use <strong>Restore mode</strong> to bring pixels back</li>
                <li>Assign a label to each cluster using buttons or keys</li>
                <li>Navigate between clusters using arrow buttons or keys</li>
                <li>Complete all clusters to proceed</li>
              </ol>
            </div>
          </div>
        </div>

        {/* Back Button */}
        <div className="text-center mt-6">
          <button
            onClick={() => router.push('/mode-selection')}
            className="text-gray-600 hover:text-gray-800 font-medium"
          >
            ← Back to Mode Selection
          </button>
        </div>
      </div>
    </div>
  );
}
