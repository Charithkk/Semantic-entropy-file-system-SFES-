import { Canvas } from '@react-three/fiber';
import { OrbitControls, Text, Sphere } from '@react-three/drei';
import type { FileMetadata } from '../types/file';
import { useMemo } from 'react';

interface ThreeDViewProps {
  files: FileMetadata[];
}

function FileNode({ file, position }: { file: FileMetadata; position: [number, number, number] }) {
  const color = useMemo(() => {
    // Color files by cluster
    const colors = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#14b8a6'];
    return colors[file.cluster_label % colors.length] || '#6b7280';
  }, [file.cluster_label]);

  return (
    <group position={position}>
      <Sphere args={[0.05, 16, 16]}>
        <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.3} />
      </Sphere>
      <Text
        position={[0, -0.1, 0]}
        fontSize={0.04}
        color="white"
        anchorX="center"
        anchorY="top"
        outlineWidth={0.002}
        outlineColor="#000000"
      >
        {file.file_name}
      </Text>
    </group>
  );
}

export default function ThreeDView({ files }: ThreeDViewProps) {
  return (
    <div style={{ width: '100%', height: '100%', background: '#0a0a0a' }}>
      <Canvas
        camera={{
          position: [0, 0, 3],
          fov: 75,
          near: 0.1,
          far: 1000
        }}
      >
        {/* Lighting */}
        <ambientLight intensity={0.5} />
        <pointLight position={[10, 10, 10]} intensity={0.8} />
        <pointLight position={[-10, -10, -10]} intensity={0.5} />
        
        {/* Camera controls for flythrough */}
        <OrbitControls
          enableDamping
          dampingFactor={0.05}
          rotateSpeed={0.5}
          zoomSpeed={1.2}
          panSpeed={0.8}
          minDistance={0.5}
          maxDistance={10}
        />

        {/* Render file nodes */}
        {files.map((file) => {
          // Scale coordinates to reasonable 3D space (z is already normalized to [-1, 1])
          const x = (file.x - 400) / 200; // Convert from canvas coords to 3D space
          const y = -(file.y - 300) / 200; // Invert y and center
          const z = file.z || 0; // Use z coordinate directly (already normalized)
          
          return (
            <FileNode
              key={file.file_path}
              file={file}
              position={[x, y, z]}
            />
          );
        })}

        {/* Grid helper for reference */}
        <gridHelper args={[10, 10, '#222222', '#111111']} rotation={[Math.PI / 2, 0, 0]} />
      </Canvas>
    </div>
  );
}
