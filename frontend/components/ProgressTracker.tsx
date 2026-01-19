'use client';

import { useEffect, useState } from 'react';

interface Checkpoint {
  block: number;
  visualization: string;
  metrics: {
    block: number;
    reward: number;
    efficiency: number;
    green_coverage: number;
    road_coverage: number;
    infrastructure_coverage: number;
    free_land: number;
  };
  progress: number;
  status: string;
}

interface ProgressTrackerProps {
  checkpoints: Checkpoint[];
  currentBlock: number;
}

export default function ProgressTracker({ checkpoints, currentBlock }: ProgressTrackerProps) {
  const [selectedBlock, setSelectedBlock] = useState<number | null>(null);
  const [compareBlocks, setCompareBlocks] = useState<number[]>([]);

  const blocks = [1, 3, 6, 9, 12, 15];

  const getCheckpoint = (block: number) => {
    return checkpoints.find((cp) => cp.block === block);
  };

  const handleBlockClick = (block: number) => {
    if (getCheckpoint(block)) {
      setSelectedBlock(block);
    }
  };

  const toggleCompare = (block: number) => {
    if (compareBlocks.includes(block)) {
      setCompareBlocks(compareBlocks.filter((b) => b !== block));
    } else if (compareBlocks.length < 2) {
      setCompareBlocks([...compareBlocks, block]);
    }
  };

  const selectedCheckpoint = selectedBlock ? getCheckpoint(selectedBlock) : null;

  return (
    <div className="space-y-6">
      {/* Progress Timeline */}
      <div className="bg-white rounded-xl shadow-lg p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4">Optimization Progress</h3>
        
        {/* Timeline */}
        <div className="relative mb-8">
          <div className="absolute top-5 left-0 right-0 h-1 bg-gray-200">
            <div
              className="h-full bg-indigo-600 transition-all duration-500"
              style={{ width: `${(currentBlock / 15) * 100}%` }}
            />
          </div>
          
          <div className="relative flex justify-between">
            {blocks.map((block) => {
              const checkpoint = getCheckpoint(block);
              const isCompleted = checkpoint !== undefined;
              const isCurrent = block === currentBlock;
              
              return (
                <div
                  key={block}
                  onClick={() => handleBlockClick(block)}
                  className={`flex flex-col items-center cursor-pointer ${
                    isCompleted ? 'opacity-100' : 'opacity-50'
                  }`}
                >
                  <div
                    className={`w-10 h-10 rounded-full flex items-center justify-center font-bold text-sm transition-all ${
                      isCurrent
                        ? 'bg-indigo-600 text-white ring-4 ring-indigo-200 animate-pulse'
                        : isCompleted
                        ? 'bg-green-500 text-white'
                        : 'bg-gray-300 text-gray-600'
                    }`}
                  >
                    {isCompleted ? '✓' : block}
                  </div>
                  <span className="text-xs text-gray-600 mt-2">Block {block}</span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Current Status */}
        {currentBlock > 0 && (
          <div className="bg-indigo-50 p-4 rounded-lg">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-semibold text-indigo-900">
                  Processing Block {currentBlock}
                </p>
                <p className="text-xs text-indigo-700">
                  DQN optimization in progress...
                </p>
              </div>
              <div className="text-2xl font-bold text-indigo-600">
                {Math.round((currentBlock / 15) * 100)}%
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Selected Checkpoint Details */}
      {selectedCheckpoint && (
        <div className="bg-white rounded-xl shadow-lg p-6">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-xl font-bold text-gray-800">
              Block {selectedCheckpoint.block} Details
            </h3>
            <button
              onClick={() => toggleCompare(selectedCheckpoint.block)}
              className={`px-4 py-2 rounded-lg text-sm font-medium ${
                compareBlocks.includes(selectedCheckpoint.block)
                  ? 'bg-indigo-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              {compareBlocks.includes(selectedCheckpoint.block)
                ? 'Remove from Compare'
                : 'Add to Compare'}
            </button>
          </div>

          {/* Visualization */}
          <img
            src={selectedCheckpoint.visualization}
            alt={`Block ${selectedCheckpoint.block}`}
            className="w-full rounded-lg border border-gray-200 mb-4"
          />

          {/* Metrics */}
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            <div className="bg-blue-50 p-3 rounded-lg">
              <p className="text-xs text-gray-600">Reward</p>
              <p className="text-xl font-bold text-blue-600">
                {selectedCheckpoint.metrics.reward.toFixed(2)}
              </p>
            </div>
            <div className="bg-green-50 p-3 rounded-lg">
              <p className="text-xs text-gray-600">Efficiency</p>
              <p className="text-xl font-bold text-green-600">
                {selectedCheckpoint.metrics.efficiency.toFixed(1)}%
              </p>
            </div>
            <div className="bg-emerald-50 p-3 rounded-lg">
              <p className="text-xs text-gray-600">Green Coverage</p>
              <p className="text-xl font-bold text-emerald-600">
                {selectedCheckpoint.metrics.green_coverage.toFixed(1)}%
              </p>
            </div>
            <div className="bg-gray-50 p-3 rounded-lg">
              <p className="text-xs text-gray-600">Road Coverage</p>
              <p className="text-xl font-bold text-gray-600">
                {selectedCheckpoint.metrics.road_coverage.toFixed(1)}%
              </p>
            </div>
            <div className="bg-orange-50 p-3 rounded-lg">
              <p className="text-xs text-gray-600">Infrastructure</p>
              <p className="text-xl font-bold text-orange-600">
                {selectedCheckpoint.metrics.infrastructure_coverage.toFixed(1)}%
              </p>
            </div>
            <div className="bg-yellow-50 p-3 rounded-lg">
              <p className="text-xs text-gray-600">Free Land</p>
              <p className="text-xl font-bold text-yellow-600">
                {selectedCheckpoint.metrics.free_land.toFixed(1)}%
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Side-by-Side Comparison */}
      {compareBlocks.length === 2 && (
        <div className="bg-white rounded-xl shadow-lg p-6">
          <h3 className="text-xl font-bold text-gray-800 mb-4">
            Compare Blocks {compareBlocks[0]} vs {compareBlocks[1]}
          </h3>
          <div className="grid md:grid-cols-2 gap-4">
            {compareBlocks.map((block) => {
              const checkpoint = getCheckpoint(block);
              if (!checkpoint) return null;
              
              return (
                <div key={block}>
                  <h4 className="font-semibold text-gray-700 mb-2">Block {block}</h4>
                  <img
                    src={checkpoint.visualization}
                    alt={`Block ${block}`}
                    className="w-full rounded-lg border border-gray-200 mb-2"
                  />
                  <div className="grid grid-cols-2 gap-2 text-xs">
                    <div className="bg-green-50 p-2 rounded">
                      <p className="text-gray-600">Green</p>
                      <p className="font-bold text-green-600">
                        {checkpoint.metrics.green_coverage.toFixed(1)}%
                      </p>
                    </div>
                    <div className="bg-blue-50 p-2 rounded">
                      <p className="text-gray-600">Efficiency</p>
                      <p className="font-bold text-blue-600">
                        {checkpoint.metrics.efficiency.toFixed(1)}%
                      </p>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}
