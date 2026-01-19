'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { getWebSocketURL } from '@/lib/api';
import ProgressTracker from '@/components/ProgressTracker';

interface Checkpoint {
  block: number;
  visualization: string;
  metrics: any;
  progress: number;
  status: string;
}

export default function Optimize() {
  const router = useRouter();
  const [sessionId, setSessionId] = useState<string>('');
  const [checkpoints, setCheckpoints] = useState<Checkpoint[]>([]);
  const [currentBlock, setCurrentBlock] = useState(0);
  const [status, setStatus] = useState<'connecting' | 'optimizing' | 'completed' | 'error'>('connecting');
  const [error, setError] = useState<string>('');

  useEffect(() => {
    const storedSessionId = sessionStorage.getItem('session_id');
    const storedMode = sessionStorage.getItem('mode');

    if (!storedSessionId || storedMode !== 'optimize') {
      router.push('/');
      return;
    }

    setSessionId(storedSessionId);
    connectWebSocket(storedSessionId);
  }, [router]);

  const connectWebSocket = (sid: string) => {
    const wsUrl = getWebSocketURL(sid);
    const ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      console.log('WebSocket connected');
      setStatus('optimizing');
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);

      if (data.error) {
        setError(data.error);
        setStatus('error');
        return;
      }

      if (data.status === 'started') {
        console.log('Optimization started');
        return;
      }

      if (data.status === 'completed') {
        setStatus('completed');
        return;
      }

      // Checkpoint received
      if (data.block && data.visualization) {
        setCheckpoints((prev) => [...prev, data]);
        setCurrentBlock(data.block);
      }
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      setError('Connection error');
      setStatus('error');
    };

    ws.onclose = () => {
      console.log('WebSocket closed');
    };

    return () => {
      ws.close();
    };
  };

  const handleViewResults = () => {
    router.push('/results');
  };

  if (status === 'connecting') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-indigo-600 mb-4"></div>
          <h2 className="text-2xl font-bold text-gray-800 mb-2">
            Connecting to Optimizer...
          </h2>
          <p className="text-gray-600">Establishing real-time connection</p>
        </div>
      </div>
    );
  }

  if (status === 'error') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="max-w-md bg-white rounded-xl shadow-lg p-8 text-center">
          <div className="text-red-500 text-5xl mb-4">⚠️</div>
          <h2 className="text-2xl font-bold text-gray-800 mb-2">Error</h2>
          <p className="text-gray-600 mb-6">{error || 'An unknown error occurred'}</p>
          <button
            onClick={() => router.push('/')}
            className="px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
          >
            Start Over
          </button>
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
            🔧 DQN City Layout Optimization
          </h1>
          <p className="text-lg text-gray-600">
            {status === 'optimizing'
              ? 'Progressive optimization through 15 blocks'
              : 'Optimization Complete!'}
          </p>
        </div>

        {/* Progress Tracker */}
        <div className="max-w-6xl mx-auto">
          <ProgressTracker checkpoints={checkpoints} currentBlock={currentBlock} />
        </div>

        {/* Completion Card */}
        {status === 'completed' && (
          <div className="max-w-2xl mx-auto mt-8 bg-white rounded-xl shadow-lg p-8 text-center">
            <div className="text-green-500 text-6xl mb-4">✅</div>
            <h2 className="text-3xl font-bold text-gray-800 mb-4">
              Optimization Complete!
            </h2>
            <p className="text-gray-600 mb-6">
              Your city layout has been optimized across all 15 blocks.
              View the detailed results and comparisons.
            </p>
            <div className="flex gap-4 justify-center">
              <button
                onClick={handleViewResults}
                className="px-8 py-3 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700"
              >
                View Results →
              </button>
              <button
                onClick={() => router.push('/')}
                className="px-8 py-3 bg-gray-200 text-gray-700 rounded-lg font-medium hover:bg-gray-300"
              >
                Start New Project
              </button>
            </div>
          </div>
        )}

        {/* Real-time Stats */}
        {status === 'optimizing' && checkpoints.length > 0 && (
          <div className="max-w-6xl mx-auto mt-8 bg-white rounded-xl shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-4">Live Metrics</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="text-center p-4 bg-gradient-to-br from-blue-50 to-blue-100 rounded-lg">
                <p className="text-sm text-gray-600 mb-1">Blocks Completed</p>
                <p className="text-3xl font-bold text-blue-600">
                  {checkpoints.length} / 6
                </p>
              </div>
              <div className="text-center p-4 bg-gradient-to-br from-green-50 to-green-100 rounded-lg">
                <p className="text-sm text-gray-600 mb-1">Green Coverage</p>
                <p className="text-3xl font-bold text-green-600">
                  {checkpoints[checkpoints.length - 1]?.metrics.green_coverage.toFixed(1)}%
                </p>
              </div>
              <div className="text-center p-4 bg-gradient-to-br from-purple-50 to-purple-100 rounded-lg">
                <p className="text-sm text-gray-600 mb-1">Efficiency</p>
                <p className="text-3xl font-bold text-purple-600">
                  {checkpoints[checkpoints.length - 1]?.metrics.efficiency.toFixed(1)}%
                </p>
              </div>
              <div className="text-center p-4 bg-gradient-to-br from-orange-50 to-orange-100 rounded-lg">
                <p className="text-sm text-gray-600 mb-1">Reward Score</p>
                <p className="text-3xl font-bold text-orange-600">
                  {checkpoints[checkpoints.length - 1]?.metrics.reward.toFixed(1)}
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
