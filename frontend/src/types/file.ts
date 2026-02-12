/**
 * SEFS Type Definitions
 * TypeScript interfaces for file metadata and SEFS state.
 */

export interface FileMetadata {
  file_name: string;
  file_path: string;
  original_path: string;
  current_folder: string;
  cluster_label: number;
  cluster_name: string;
  x: number;
  y: number;
  z: number;
  extension: string;
  size_bytes: number;
  text_preview: string;
  is_pinned: boolean;
  pinned_folder: string;
  bookmarks: string[];
}

export interface ClusterInfo {
  id: number;
  name: string;
  file_count: number;
  files: string[];
}

export interface SEFSState {
  files: FileMetadata[];
  clusters: ClusterInfo[];
  total_files: number;
  total_clusters: number;
  timestamp: string;
}

export interface WSMessage {
  type: "state_update" | "notification" | "pong";
  data?: SEFSState;
  message?: string;
  level?: string;
  timestamp: string;
}

// Cluster color palette - Professional Olive Theme
export const CLUSTER_COLORS: string[] = [
  "#7D9645", // Primary green
  "#D4BA4F", // Muted gold
  "#8B9068", // Muted olive
  "#7A8F7A", // Sage green
  "#637835", // Dark primary
  "#B19A3E", // Dark gold
  "#6F7454", // Dark olive
  "#627262", // Dark sage
  "#98AD5D", // Light primary
  "#EDD977", // Light gold
  "#A3A881", // Light olive
  "#98AA98", // Light sage
];

export function getClusterColor(label: number): string {
  if (label < 0) return "#6b7280"; // Gray for unclustered
  return CLUSTER_COLORS[label % CLUSTER_COLORS.length];
}
