import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export interface ClusterData {
  cluster_id: number;
  image: string;
}

export interface SegmentResponse {
  session_id: string;
  num_clusters: number;
  clusters: ClusterData[];
}

export interface LabelResponse {
  session_id: string;
  env_visualization: string;
  blocks_visualization: string;
  block_count: number;
  message: string;
}

export interface OptimizationCheckpoint {
  block: number;
  state: number[][];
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

export interface RoadBuildResult {
  session_id: string;
  method: string;
  visualization: string;
  metrics: {
    method: string;
    new_roads_pixels: number;
    new_green_pixels: number;
    road_coverage: number;
    green_coverage: number;
    iterations_completed: number;
  };
}

export const uploadImage = async (file: File): Promise<{ session_id: string }> => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post('/api/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const segmentImage = async (
  sessionId: string,
  numClusters: number = 7
): Promise<SegmentResponse> => {
  const response = await api.post(`/api/segment/${sessionId}?num_clusters=${numClusters}`);
  return response.data;
};

export const applyLabels = async (
  sessionId: string,
  clusterLabels: Record<string, string>
): Promise<LabelResponse> => {
  const response = await api.post('/api/label', {
    session_id: sessionId,
    cluster_labels: clusterLabels,
  });
  return response.data;
};

export const getBlocks = async (sessionId: string) => {
  const response = await api.get(`/api/blocks/${sessionId}`);
  return response.data;
};

export const buildRoads = async (
  sessionId: string,
  method: string,
  params: {
    threshold: number;
    start_width: number;
    decay: number;
    max_iters: number;
    green_width: number;
  }
): Promise<RoadBuildResult> => {
  const response = await api.post('/api/build-roads', {
    session_id: sessionId,
    method,
    ...params,
  });
  return response.data;
};

export const getResult = async (sessionId: string) => {
  const response = await api.get(`/api/result/${sessionId}`);
  return response.data;
};

export const deleteSession = async (sessionId: string) => {
  const response = await api.delete(`/api/session/${sessionId}`);
  return response.data;
};

export const getWebSocketURL = (sessionId: string): string => {
  const wsBase = API_BASE_URL.replace('http', 'ws');
  return `${wsBase}/ws/optimize/${sessionId}`;
};
