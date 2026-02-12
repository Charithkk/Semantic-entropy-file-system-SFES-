import React from 'react';
import type { ClusterInfo } from '../types/file';
import { CLUSTER_COLORS } from '../types/file';

interface ClusterLegendProps {
  clusters: ClusterInfo[];
}

const ClusterLegend: React.FC<ClusterLegendProps> = ({ clusters }) => {
  if (!clusters || clusters.length === 0) {
    return null;
  }

  return (
    <div className="absolute top-4 right-4 bg-white bg-opacity-80 backdrop-blur-sm p-4 rounded-lg shadow-md border border-olive-200 max-w-xs max-h-96 overflow-y-auto">
      <h3 className="text-lg font-bold text-primary-800 mb-3">Cluster Legend</h3>
      <ul className="space-y-2">
        {clusters.map((cluster) => (
          <li key={cluster.id} className="flex items-center">
            <span
              className="w-4 h-4 rounded-full mr-3 flex-shrink-0"
              style={{ backgroundColor: CLUSTER_COLORS[cluster.id % CLUSTER_COLORS.length] }}
            ></span>
            <span className="text-sm text-neutral-700 font-medium truncate" title={cluster.name}>
              {cluster.name}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default ClusterLegend;
