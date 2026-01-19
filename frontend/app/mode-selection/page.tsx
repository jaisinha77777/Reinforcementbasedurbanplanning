'use client';

import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';

export default function ModeSelection() {
  const router = useRouter();
  const [sessionId, setSessionId] = useState<string>('');

  useEffect(() => {
    const storedSessionId = sessionStorage.getItem('session_id');
    if (!storedSessionId) {
      router.push('/');
    } else {
      setSessionId(storedSessionId);
    }
  }, [router]);

  const handleModeSelect = (mode: 'optimize' | 'build') => {
    sessionStorage.setItem('mode', mode);
    router.push('/segmentation');
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-12">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-800 mb-4">
            Choose Your Planning Mode
          </h1>
          <p className="text-lg text-gray-600">
            Select how you want to transform your urban space
          </p>
        </div>

        {/* Mode Cards */}
        <div className="max-w-5xl mx-auto grid md:grid-cols-2 gap-8">
          {/* Optimize Mode */}
          <div
            onClick={() => handleModeSelect('optimize')}
            className="bg-white rounded-2xl shadow-xl p-8 cursor-pointer hover:shadow-2xl hover:scale-105 transition-all duration-300 border-2 border-transparent hover:border-indigo-500"
          >
            <div className="text-6xl mb-6 text-center">🔧</div>
            <h2 className="text-2xl font-bold text-gray-800 mb-4 text-center">
              Optimize Existing City Layouts
            </h2>
            <div className="mb-6">
              <p className="text-gray-600 mb-4">
                For semi-built or urbanized locations with infrastructure prevalent largely
              </p>
              <ul className="space-y-2 text-sm text-gray-600">
                <li className="flex items-start">
                  <span className="text-green-500 mr-2">✓</span>
                  Uses DQN reinforcement learning
                </li>
                <li className="flex items-start">
                  <span className="text-green-500 mr-2">✓</span>
                  Progressive optimization through 15 blocks
                </li>
                <li className="flex items-start">
                  <span className="text-green-500 mr-2">✓</span>
                  Real-time visualization of improvements
                </li>
                <li className="flex items-start">
                  <span className="text-green-500 mr-2">✓</span>
                  Optimizes spatial layouts and resource allocation
                </li>
              </ul>
            </div>
            <div className="bg-indigo-50 p-4 rounded-lg">
              <p className="text-xs text-indigo-700 font-medium">
                <strong>Best for:</strong> Cities with existing infrastructure, roads, and buildings
              </p>
            </div>
          </div>

          {/* Build Mode */}
          <div
            onClick={() => handleModeSelect('build')}
            className="bg-white rounded-2xl shadow-xl p-8 cursor-pointer hover:shadow-2xl hover:scale-105 transition-all duration-300 border-2 border-transparent hover:border-green-500"
          >
            <div className="text-6xl mb-6 text-center">🛣️</div>
            <h2 className="text-2xl font-bold text-gray-800 mb-4 text-center">
              Build From Ground Up
            </h2>
            <div className="mb-6">
              <p className="text-gray-600 mb-4">
                Build complete road and greenery networks for undeveloped land
              </p>
              <ul className="space-y-2 text-sm text-gray-600">
                <li className="flex items-start">
                  <span className="text-green-500 mr-2">✓</span>
                  Two algorithmic approaches (PCA & Fixed)
                </li>
                <li className="flex items-start">
                  <span className="text-green-500 mr-2">✓</span>
                  Iterative road network growth
                </li>
                <li className="flex items-start">
                  <span className="text-green-500 mr-2">✓</span>
                  Automatic green buffer zones
                </li>
                <li className="flex items-start">
                  <span className="text-green-500 mr-2">✓</span>
                  Customizable parameters for fine-tuning
                </li>
              </ul>
            </div>
            <div className="bg-green-50 p-4 rounded-lg">
              <p className="text-xs text-green-700 font-medium">
                <strong>Best for:</strong> Undeveloped land, greenfield projects, expansion areas
              </p>
            </div>
          </div>
        </div>

        {/* Back Button */}
        <div className="text-center mt-8">
          <button
            onClick={() => router.push('/')}
            className="text-gray-600 hover:text-gray-800 font-medium"
          >
            ← Back to Upload
          </button>
        </div>
      </div>
    </div>
  );
}
