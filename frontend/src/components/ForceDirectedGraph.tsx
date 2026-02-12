import { useEffect, useRef, useState } from 'react';
import {
  forceSimulation,
  forceManyBody,
  forceCenter,
  forceCollide,
  forceLink
} from 'd3-force';
import type { SimulationNodeDatum, SimulationLinkDatum } from 'd3-force';
import type { FileMetadata } from '../types/file';

interface ForceDirectedGraphProps {
  files: FileMetadata[];
}

interface Node extends SimulationNodeDatum {
  id: string;
  file: FileMetadata;
  x?: number;
  y?: number;
  vx?: number;
  vy?: number;
}

interface Link extends SimulationLinkDatum<Node> {
  source: Node | string;
  target: Node | string;
}

export default function ForceDirectedGraph({ files }: ForceDirectedGraphProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [dimensions, setDimensions] = useState({ width: 800, height: 600 });

  useEffect(() => {
    const updateDimensions = () => {
      if (canvasRef.current?.parentElement) {
        const parent = canvasRef.current.parentElement;
        setDimensions({
          width: parent.clientWidth,
          height: parent.clientHeight
        });
      }
    };

    updateDimensions();
    window.addEventListener('resize', updateDimensions);
    return () => window.removeEventListener('resize', updateDimensions);
  }, []);

  useEffect(() => {
    if (!canvasRef.current || files.length === 0) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Create nodes from files
    const nodes: Node[] = files.map(file => ({
      id: file.file_path,
      file,
      x: dimensions.width / 2 + (Math.random() - 0.5) * 200,
      y: dimensions.height / 2 + (Math.random() - 0.5) * 200
    }));

    // Create links between nodes in the same cluster
    const links: Link[] = [];
    const clusterGroups = new Map<number, Node[]>();
    
    nodes.forEach(node => {
      const cluster = node.file.cluster_label;
      if (!clusterGroups.has(cluster)) {
        clusterGroups.set(cluster, []);
      }
      clusterGroups.get(cluster)!.push(node);
    });

    // Link nodes within same cluster
    clusterGroups.forEach(clusterNodes => {
      for (let i = 0; i < clusterNodes.length; i++) {
        for (let j = i + 1; j < clusterNodes.length; j++) {
          links.push({
            source: clusterNodes[i].id,
            target: clusterNodes[j].id
          });
        }
      }
    });

    // Set up force simulation
    const simulation = forceSimulation<Node>(nodes)
      .force('charge', forceManyBody().strength(-300))
      .force('center', forceCenter(dimensions.width / 2, dimensions.height / 2))
      .force('collision', forceCollide().radius(50))
      .force('link', forceLink<Node, Link>(links).id(d => d.id).distance(100))
      .alpha(1)
      .alphaDecay(0.02);

    // Color palette for clusters
    const colors = ['#3b82f6', '#ef4444', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#14b8a6'];

    // Animation loop
    simulation.on('tick', () => {
      ctx.save();
      ctx.clearRect(0, 0, dimensions.width, dimensions.height);
      
      // Apply zoom and pan transformations
      ctx.translate(panOffset.x, panOffset.y);
      ctx.scale(zoomLevel, zoomLevel);

      // Draw links
      ctx.strokeStyle = 'rgba(100, 100, 100, 0.3)';
      ctx.lineWidth = 1 / zoomLevel;
      links.forEach(link => {
        const source = link.source as Node;
        const target = link.target as Node;
        if (source.x && source.y && target.x && target.y) {
          ctx.beginPath();
          ctx.moveTo(source.x, source.y);
          ctx.lineTo(target.x, target.y);
          ctx.stroke();
        }
      });

      // Draw nodes
      nodes.forEach(node => {
        if (!node.x || !node.y) return;

        const color = colors[node.file.cluster_label % colors.length] || '#6b7280';
        const radius = 8;

        // Draw node circle
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.arc(node.x, node.y, radius, 0, 2 * Math.PI);
        ctx.fill();

        // Draw glow effect
        ctx.shadowBlur = 10 / zoomLevel;
        ctx.shadowColor = color;
        ctx.fill();
        ctx.shadowBlur = 0;

        // Draw label (scale with zoom)
        ctx.fillStyle = '#ffffff';
        ctx.font = `${10 / zoomLevel}px sans-serif`;
        ctx.textAlign = 'center';
        ctx.fillText(node.file.file_name, node.x, node.y + 20 / zoomLevel);
      });
      
      ctx.restore();
    });

    // Drag interaction with improved responsiveness
    let dragNode: Node | null = null;
    let isPanning = false;
    let panStart = { x: 0, y: 0 };
    let panOffset = { x: 0, y: 0 };
    let zoomLevel = 1;

    const handleMouseDown = (e: MouseEvent) => {
      const rect = canvas.getBoundingClientRect();
      const x = (e.clientX - rect.left - panOffset.x) / zoomLevel;
      const y = (e.clientY - rect.top - panOffset.y) / zoomLevel;

      // Check if clicking on a node
      dragNode = nodes.find(node => {
        if (!node.x || !node.y) return false;
        const dx = node.x - x;
        const dy = node.y - y;
        return Math.sqrt(dx * dx + dy * dy) < 20;
      }) || null;

      if (dragNode) {
        // Fix node position while dragging
        dragNode.fx = dragNode.x;
        dragNode.fy = dragNode.y;
        simulation.alphaTarget(0.3).restart();
        canvas.style.cursor = 'grabbing';
      } else {
        // Start panning
        isPanning = true;
        panStart = { x: e.clientX, y: e.clientY };
        canvas.style.cursor = 'move';
      }
    };

    const handleMouseMove = (e: MouseEvent) => {
      const rect = canvas.getBoundingClientRect();
      
      if (dragNode) {
        // Drag node
        const x = (e.clientX - rect.left - panOffset.x) / zoomLevel;
        const y = (e.clientY - rect.top - panOffset.y) / zoomLevel;
        dragNode.fx = x;
        dragNode.fy = y;
        dragNode.x = x;
        dragNode.y = y;
      } else if (isPanning) {
        // Pan canvas
        panOffset.x += e.clientX - panStart.x;
        panOffset.y += e.clientY - panStart.y;
        panStart = { x: e.clientX, y: e.clientY };
      } else {
        // Hover effect
        const x = (e.clientX - rect.left - panOffset.x) / zoomLevel;
        const y = (e.clientY - rect.top - panOffset.y) / zoomLevel;
        const hoverNode = nodes.find(node => {
          if (!node.x || !node.y) return false;
          const dx = node.x - x;
          const dy = node.y - y;
          return Math.sqrt(dx * dx + dy * dy) < 20;
        });
        canvas.style.cursor = hoverNode ? 'grab' : 'default';
      }
    };

    const handleMouseUp = () => {
      if (dragNode) {
        // Release node
        dragNode.fx = null;
        dragNode.fy = null;
        dragNode = null;
        simulation.alphaTarget(0);
      }
      isPanning = false;
      canvas.style.cursor = 'default';
    };

    const handleWheel = (e: WheelEvent) => {
      e.preventDefault();
      const zoomFactor = e.deltaY > 0 ? 0.9 : 1.1;
      zoomLevel *= zoomFactor;
      zoomLevel = Math.max(0.5, Math.min(zoomLevel, 3)); // Limit zoom range
    };

    canvas.addEventListener('mousedown', handleMouseDown);
    canvas.addEventListener('mousemove', handleMouseMove);
    canvas.addEventListener('mouseup', handleMouseUp);
    canvas.addEventListener('mouseleave', handleMouseUp);
    canvas.addEventListener('wheel', handleWheel, { passive: false });

    return () => {
      simulation.stop();
      canvas.removeEventListener('mousedown', handleMouseDown);
      canvas.removeEventListener('mousemove', handleMouseMove);
      canvas.removeEventListener('mouseup', handleMouseUp);
      canvas.removeEventListener('mouseleave', handleMouseUp);
      canvas.removeEventListener('wheel', handleWheel);
    };
  }, [files, dimensions]);

  return (
    <canvas
      ref={canvasRef}
      width={dimensions.width}
      height={dimensions.height}
      style={{
        width: '100%',
        height: '100%',
        background: '#0a0a0a'
      }}
    />
  );
}
