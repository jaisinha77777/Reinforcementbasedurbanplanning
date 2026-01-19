'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { getResult } from '@/lib/api';

export default function Results() {
  const router = useRouter();
  const [sessionId, setSessionId] = useState<string>('');
  const [mode, setMode] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [visualization, setVisualization] = useState<string>('');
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
    loadResults(storedSessionId);
  }, [router]);

  const loadResults = async (sid: string) => {
    setLoading(true);
    setError('');

    try {
      const result = await getResult(sid);
      setVisualization(result.visualization);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load results');
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = () => {
    if (!visualization) return;

    // Create download link
    const link = document.createElement('a');
    link.href = visualization;
    link.download = `urban-planning-result-${sessionId}.png`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleStartNew = () => {
    // Clear session
    sessionStorage.removeItem('session_id');
    sessionStorage.removeItem('mode');
    router.push('/');
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-16 w-16 border-t-4 border-b-4 border-indigo-600 mb-4"></div>
          <h2 className="text-2xl font-bold text-gray-800 mb-2">Loading Results...</h2>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="max-w-md bg-white rounded-xl shadow-lg p-8 text-center">
          <div className="text-red-500 text-5xl mb-4">⚠️</div>
          <h2 className="text-2xl font-bold text-gray-800 mb-2">Error</h2>
          <p className="text-gray-600 mb-6">{error}</p>
          <button
            onClick={handleStartNew}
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
      <div className="container mx-auto px-4 py-12">
        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-5xl font-bold text-gray-800 mb-4">
            🎉 Results Ready!
          </h1>
          <p className="text-xl text-gray-600">
            {mode === 'optimize'
              ? 'Your city layout has been optimized using DQN reinforcement learning'
              : 'Your road network has been generated from ground up'}
          </p>
        </div>

        {/* Main Result Card */}
        <div className="max-w-4xl mx-auto bg-white rounded-2xl shadow-2xl overflow-hidden mb-8">
          {/* Result Image */}
          <div className="relative">
            {visualization && (
              <img
                src={visualization}
                alt="Final Result"
                className="w-full"
              />
            )}
            <div className="absolute top-4 right-4">
              <span className="bg-green-500 text-white px-4 py-2 rounded-full font-semibold shadow-lg">
                ✓ Complete
              </span>
            </div>
          </div>

          {/* Actions */}
          <div className="p-8">
            <div className="grid md:grid-cols-3 gap-4">
              <button
                onClick={handleDownload}
                className="flex items-center justify-center gap-2 px-6 py-3 bg-indigo-600 text-white rounded-lg font-medium hover:bg-indigo-700 transition-colors"
              >
                <svg
                  className="w-5 h-5"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"
                  />
                </svg>
                Download Image
              </button>

              <button
                onClick={() => router.push(mode === 'optimize' ? '/optimize' : '/build')}
                className="px-6 py-3 bg-gray-200 text-gray-700 rounded-lg font-medium hover:bg-gray-300 transition-colors"
              >
                ← Back to {mode === 'optimize' ? 'Optimizer' : 'Builder'}
              </button>

              <button
                onClick={handleStartNew}
                className="px-6 py-3 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 transition-colors"
              >
                🆕 New Project
              </button>
            </div>
          </div>
        </div>

        {/* Info Cards */}
        <div className="max-w-4xl mx-auto grid md:grid-cols-2 gap-6">
          <div className="bg-white rounded-xl shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-3">
              {mode === 'optimize' ? '🔧 Optimization Details' : '🛣️ Generation Details'}
            </h3>
            <ul className="space-y-2 text-gray-600">
              {mode === 'optimize' ? (
                <>
                  <li className="flex items-start">
                    <span className="text-green-500 mr-2">✓</span>
                    DQN-based reinforcement learning applied
                  </li>
                  <li className="flex items-start">
                    <span className="text-green-500 mr-2">✓</span>
                    Progressive optimization through 15 blocks
                  </li>
                  <li className="flex items-start">
                    <span className="text-green-500 mr-2">✓</span>
                    Spatial layout and resource allocation optimized
                  </li>
                  <li className="flex items-start">
                    <span className="text-green-500 mr-2">✓</span>
                    Urban blocks detected and enhanced
                  </li>
                </>
              ) : (
                <>
                  <li className="flex items-start">
                    <span className="text-green-500 mr-2">✓</span>
                    Road network generated iteratively
                  </li>
                  <li className="flex items-start">
                    <span className="text-green-500 mr-2">✓</span>
                    Green buffer zones applied automatically
                  </li>
                  <li className="flex items-start">
                    <span className="text-green-500 mr-2">✓</span>
                    Customized parameters used for generation
                  </li>
                  <li className="flex items-start">
                    <span className="text-green-500 mr-2">✓</span>
                    Optimal connectivity achieved
                  </li>
                </>
              )}
            </ul>
          </div>

          <div className="bg-gradient-to-br from-indigo-50 to-purple-50 rounded-xl shadow-lg p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-3">Legend</h3>
            <div className="space-y-2">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded" style={{ backgroundColor: '#8B4513' }}></div>
                <span className="text-gray-700">Infrastructure / Buildings</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded" style={{ backgroundColor: '#00FF00' }}></div>
                <span className="text-gray-700">Green Spaces / Parks</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded" style={{ backgroundColor: '#787878' }}></div>
                <span className="text-gray-700">Roads / Pathways</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded" style={{ backgroundColor: '#FFFF00' }}></div>
                <span className="text-gray-700">Free Land / Undeveloped</span>
              </div>
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded" style={{ backgroundColor: '#0000FF' }}></div>
                <span className="text-gray-700">Water Bodies</span>
              </div>
            </div>
          </div>
        </div>

        {/* Session Info */}
        <div className="max-w-4xl mx-auto mt-6 text-center text-sm text-gray-500">
          Session ID: {sessionId}
        </div>
      </div>
    </div>
  );
}
