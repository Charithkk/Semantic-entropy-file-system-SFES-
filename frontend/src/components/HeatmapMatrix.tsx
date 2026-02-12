import { useMemo, useState } from 'react';
import type { FileMetadata } from '../types/file';

interface HeatmapMatrixProps {
  files: FileMetadata[];
}

export default function HeatmapMatrix({ files }: HeatmapMatrixProps) {
  const [hoveredCell, setHoveredCell] = useState<{row: number; col: number} | null>(null);

  // Calculate similarity matrix (using inverse cluster distance as proxy)
  const similarityMatrix = useMemo(() => {
    const matrix: number[][] = [];
    
    for (let i = 0; i < files.length; i++) {
      matrix[i] = [];
      for (let j = 0; j < files.length; j++) {
        if (i === j) {
          matrix[i][j] = 1; // Perfect similarity with self
        } else {
          // Higher similarity if in same cluster
          const sameCluster = files[i].cluster_label === files[j].cluster_label;
          // Use coordinates to estimate distance
          const dx = files[i].x - files[j].x;
          const dy = files[i].y - files[j].y;
          const dz = (files[i].z || 0) - (files[j].z || 0);
          const distance = Math.sqrt(dx * dx + dy * dy + dz * dz);
          
          // Normalize distance to similarity score (0-1)
          const maxDistance = 1000; // Rough estimate
          const normalizedDistance = Math.min(distance / maxDistance, 1);
          const baseSimilarity = 1 - normalizedDistance;
          
          // Boost if same cluster
          matrix[i][j] = sameCluster ? (baseSimilarity + 0.3) : baseSimilarity;
          matrix[i][j] = Math.min(matrix[i][j], 1);
        }
      }
    }
    
    return matrix;
  }, [files]);

  const getColorForSimilarity = (value: number) => {
    // Color scale from blue (low) to red (high)
    const r = Math.round(value * 255);
    const g = Math.round((1 - Math.abs(value - 0.5) * 2) * 180);
    const b = Math.round((1 - value) * 255);
    return `rgb(${r}, ${g}, ${b})`;
  };

  const cellSize = Math.max(20, Math.min(50, 800 / files.length));

  return (
    <div className="w-full h-full overflow-auto bg-black p-8">
      <div className="flex flex-col items-center">
        <h2 className="text-white text-2xl font-bold mb-4">Document Similarity Heatmap</h2>
        <p className="text-neutral-400 text-sm mb-6">
          Darker = Less Similar | Brighter = More Similar
        </p>
        
        <div className="relative">
          {/* Y-axis labels */}
          <div className="absolute" style={{ left: -150, top: cellSize + 20 }}>
            <div className="flex flex-col gap-0">
              {files.map((file, i) => (
                <div
                  key={`y-${i}`}
                  className="text-white text-xs truncate"
                  style={{ 
                    width: 140, 
                    height: cellSize, 
                    display: 'flex', 
                    alignItems: 'center',
                    justifyContent: 'flex-end',
                    paddingRight: 8,
                    opacity: hoveredCell?.row === i ? 1 : 0.6
                  }}
                  title={file.file_name}
                >
                  {file.file_name}
                </div>
              ))}
            </div>
          </div>

          {/* X-axis labels */}
          <div className="flex flex-col">
            <div className="flex" style={{ marginLeft: 0, marginBottom: 8 }}>
              {files.map((file, i) => (
                <div
                  key={`x-${i}`}
                  className="text-white text-xs"
                  style={{
                    width: cellSize,
                    height: 140,
                    display: 'flex',
                    alignItems: 'flex-end',
                    justifyContent: 'center',
                    opacity: hoveredCell?.col === i ? 1 : 0.6,
                    transformOrigin: 'bottom left',
                    transform: 'rotate(-45deg) translateX(-10px)'
                  }}
                  title={file.file_name}
                >
                  <span className="truncate w-full text-center">
                    {file.file_name.substring(0, 15)}
                  </span>
                </div>
              ))}
            </div>

            {/* Heatmap grid */}
            <div className="border border-neutral-700">
              {files.map((_, rowIdx) => (
                <div key={`row-${rowIdx}`} className="flex">
                  {files.map((__, colIdx) => {
                    const similarity = similarityMatrix[rowIdx][colIdx];
                    const isHovered = hoveredCell?.row === rowIdx || hoveredCell?.col === colIdx;
                    
                    return (
                      <div
                        key={`cell-${rowIdx}-${colIdx}`}
                        className="border border-neutral-800 transition-all relative"
                        style={{
                          width: cellSize,
                          height: cellSize,
                          backgroundColor: getColorForSimilarity(similarity),
                          opacity: isHovered ? 1 : 0.8,
                          transform: isHovered ? 'scale(1.1)' : 'scale(1)',
                          zIndex: isHovered ? 10 : 1
                        }}
                        onMouseEnter={() => setHoveredCell({ row: rowIdx, col: colIdx })}
                        onMouseLeave={() => setHoveredCell(null)}
                        title={`${files[rowIdx].file_name} ↔ ${files[colIdx].file_name}\nSimilarity: ${(similarity * 100).toFixed(1)}%`}
                      >
                        {isHovered && (
                          <div className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-2 bg-black text-white px-2 py-1 rounded text-xs whitespace-nowrap z-20 border border-neutral-600">
                            {(similarity * 100).toFixed(1)}%
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Legend */}
        <div className="mt-8 flex items-center gap-4">
          <span className="text-white text-sm">Similarity:</span>
          <div className="flex items-center gap-2">
            <div className="w-40 h-6 rounded" style={{
              background: 'linear-gradient(90deg, rgb(0,0,255) 0%, rgb(180,90,180) 50%, rgb(255,0,0) 100%)'
            }}></div>
            <div className="flex justify-between w-40 text-xs text-neutral-400">
              <span>0%</span>
              <span>50%</span>
              <span>100%</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
