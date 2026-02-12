/**
 * SEFS Semantic Graph Component
 * Professional visualization with lucide-react icons
 * Enhanced with drag-and-drop file movement
 */

import React, { useCallback, useMemo, useState } from "react";
import { FileText, File, Folder, Bookmark } from "lucide-react";
import {
    ReactFlow,
    Background,
    Handle,
    Position,
    useReactFlow,
} from "@xyflow/react";
import type { Node, NodeProps } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import type { FileMetadata, ClusterInfo } from "../types/file";
import { getClusterColor } from "../types/file";
import type { VisualizationMode } from "./VisualizationSwitcher";
import ThreeDView from "./ThreeDView";
import ForceDirectedGraph from "./ForceDirectedGraph";
import HeatmapMatrix from "./HeatmapMatrix";

interface SemanticGraphProps {
    files: FileMetadata[];
    clusters: ClusterInfo[];
    mode: VisualizationMode;
}

// Global drag state
let draggedNode: { id: string; type: string; filePath: string; fileName: string } | null = null;
let dropTargetFolder: string | null = null;

interface FileNodeData {
    label: string;
    metadata: FileMetadata;
    clusterColor: string;
    [key: string]: unknown;
}

function FileNode({ data, id }: NodeProps<Node<FileNodeData>>) {
    const meta = data.metadata as FileMetadata;
    const color = data.clusterColor as string;
    const [showTooltip, setShowTooltip] = useState(false);
    const [isDragging, setIsDragging] = useState(false);

    const getFileIconInfo = (ext: string) => {
        const extension = ext.toLowerCase();
        if (extension.includes('pdf')) return { Icon: FileText, color: '#ef4444', label: 'PDF', bg: '#fef2f2' };
        if (extension.includes('doc')) return { Icon: FileText, color: '#3b82f6', label: 'DOC', bg: '#eff6ff' };
        if (extension.includes('txt')) return { Icon: FileText, color: '#6b7280', label: 'TXT', bg: '#f9fafb' };
        return { Icon: File, color: '#84cc16', label: 'FILE', bg: '#f7fee7' };
    };

    const { Icon: FileIcon, color: iconColor, label: typeLabel, bg: iconBg } = getFileIconInfo(meta.extension);

    const handleDragStart = (e: React.DragEvent) => {
        e.stopPropagation();
        setIsDragging(true);
        draggedNode = {
            id: id as string,
            type: 'file',
            filePath: meta.file_path,
            fileName: meta.file_name
        };
        e.dataTransfer.effectAllowed = 'move';
        e.dataTransfer.setData('text/plain', meta.file_path);
    };

    const handleDragEnd = () => {
        setIsDragging(false);
        draggedNode = null;
        dropTargetFolder = null;
    };

    return (
        <div
            className="file-node group bg-white border border-neutral-200 rounded-lg p-3 shadow-sm hover:shadow-md transition-all overflow-hidden relative"
            style={{ 
                borderTop: `3px solid ${color}`, 
                width: '160px',
                opacity: isDragging ? 0.5 : 1,
                cursor: 'grab'
            }}
            draggable={true}
            onDragStart={handleDragStart}
            onDragEnd={handleDragEnd}
            onMouseEnter={() => setShowTooltip(true)}
            onMouseLeave={() => setShowTooltip(false)}
        >
            <Handle
                type="target"
                position={Position.Top}
                style={{ visibility: "hidden" }}
            />

            <div className="flex items-start gap-3 mb-2">
                <div className="p-1.5 rounded-md flex-shrink-0" style={{ backgroundColor: iconBg }}>
                    <FileIcon className="w-5 h-5" style={{ color: iconColor }} />
                </div>
                <div className="flex-1 min-w-0">
                    <div className="text-[10px] font-bold text-neutral-400 leading-tight mb-0.5">{typeLabel}</div>
                    <div className="text-xs font-semibold text-neutral-800 leading-tight truncate w-full" title={meta.file_name}>
                        {meta.file_name}
                    </div>
                </div>
            </div>

            {/* Cluster Tag */}
            <div
                className="text-[10px] font-medium px-2 py-0.5 rounded-full inline-block max-w-full truncate"
                style={{ backgroundColor: `${color}15`, color: color }}
            >
                {meta.cluster_name}
            </div>

            {/* Bookmark indicators */}
            {meta.bookmarks && meta.bookmarks.length > 0 && (
                <div className="mt-1 flex items-center gap-1">
                    <Bookmark className="w-3 h-3 text-amber-500" fill="currentColor" />
                    <span className="text-[9px] text-amber-600 font-medium">
                        {meta.bookmarks.length} bookmark{meta.bookmarks.length > 1 ? 's' : ''}
                    </span>
                </div>
            )}

            {showTooltip && (
                <div className="node-tooltip" style={{ borderColor: color }}>
                    <div className="tooltip-row">
                        <span className="tooltip-label">File:</span>
                        <span className="tooltip-value">{meta.file_name}</span>
                    </div>
                    <div className="tooltip-row">
                        <span className="tooltip-label">Cluster:</span>
                        <span className="tooltip-value" style={{ color }}>{meta.cluster_name}</span>
                    </div>
                    <div className="tooltip-row">
                        <span className="tooltip-label">Folder:</span>
                        <span className="tooltip-value">{meta.current_folder}</span>
                    </div>
                    {meta.bookmarks && meta.bookmarks.length > 0 && (
                        <div className="tooltip-row">
                            <span className="tooltip-label">Bookmarks:</span>
                            <span className="tooltip-value">{meta.bookmarks.join(', ')}</span>
                        </div>
                    )}
                    <div className="text-xs text-primary-600 mt-2 text-center font-medium">
                        Click to open
                    </div>
                </div>
            )}
            <Handle
                type="source"
                position={Position.Bottom}
                style={{ visibility: "hidden" }}
            />
        </div>
    );
}

interface ClusterBgData {
    label: string;
    color: string;
    fileCount: number;
    folderPath?: string;
    [key: string]: unknown;
}

function ClusterBackground({ data, id }: NodeProps<Node<ClusterBgData>>) {
    const color = data.color as string;
    const label = data.label as string;
    const folderPath = data.folderPath as string | undefined;
    const [isDropTarget, setIsDropTarget] = useState(false);

    const handleDragOver = (e: React.DragEvent) => {
        if (draggedNode && folderPath) {
            e.preventDefault();
            e.stopPropagation();
            e.dataTransfer.dropEffect = 'move';
            setIsDropTarget(true);
            dropTargetFolder = label;
        }
    };

    const handleDragLeave = (e: React.DragEvent) => {
        e.stopPropagation();
        setIsDropTarget(false);
        if (dropTargetFolder === label) {
            dropTargetFolder = null;
        }
    };

    const handleDrop = async (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDropTarget(false);

        if (!draggedNode || !folderPath) return;

        const sourceFile = draggedNode.filePath;
        const targetFolder = label;

        console.log(`[DRAG-DROP] Moving ${draggedNode.fileName} to ${targetFolder}`);

        try {
            const response = await fetch('http://localhost:8000/api/move-file', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    file_path: sourceFile,
                    target_folder: targetFolder
                })
            });

            const result = await response.json();
            
            if (result.success) {
                console.log('[DRAG-DROP] Move successful, requesting state refresh...');
                // Request a rescan via WebSocket to refresh the UI
                window.dispatchEvent(new CustomEvent('sefs-rescan'));
            } else {
                console.error('[DRAG-DROP] Move failed:', result.error);
                alert(`Failed to move file: ${result.error}`);
            }
        } catch (error) {
            console.error('[DRAG-DROP] Error moving file:', error);
            alert('Error moving file. Check console for details.');
        }

        draggedNode = null;
        dropTargetFolder = null;
    };

    return (
        <div 
            className="cluster-bg group" 
            style={{ 
                borderColor: isDropTarget ? '#10b981' : color, 
                backgroundColor: isDropTarget ? '#d1fae540' : `${color}05`,
                borderWidth: isDropTarget ? '3px' : '1px',
                transition: 'all 0.2s ease'
            }}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
        >
            <div
                className="cluster-label transition-all duration-300 group-hover:scale-105 group-hover:bg-white group-hover:shadow-md"
                style={{ 
                    borderColor: isDropTarget ? '#10b981' : color, 
                    color: isDropTarget ? '#10b981' : color, 
                    backgroundColor: isDropTarget ? '#d1fae520' : `${color}15`,
                    fontWeight: isDropTarget ? 'bold' : 'normal'
                }}
            >
                {isDropTarget ? '📁 Drop here' : label}
            </div>
        </div>
    );
}

const nodeTypes = {
    fileNode: FileNode,
    clusterBg: ClusterBackground,
};

const SemanticGraph: React.FC<SemanticGraphProps> = ({ files, clusters, mode }) => {
    const nodes = useMemo(() => {
        const result: Node[] = [];

        // 1. Group files by PHYSICAL FOLDER (current_folder)
        const folderGroups = new Map<string, FileMetadata[]>();
        files.forEach(f => {
            const folder = f.current_folder || 'SEFS_ROOT';
            if (!folderGroups.has(folder)) {
                folderGroups.set(folder, []);
            }
            folderGroups.get(folder)!.push(f);
        });

        // 2. Layout based on visualization mode
        if (mode === '2D') {
            // 2D Grid Layout (current implementation)
            const FILE_WIDTH = 160;
            const FILE_SPACING = 12;
            const FOLDER_PADDING = 20;
            const filesPerRow = 4;
            const FOLDER_WIDTH = (FILE_WIDTH * filesPerRow) + (FILE_SPACING * (filesPerRow - 1)) + (FOLDER_PADDING * 2);
            const COLUMNS = 2;
            const FOLDER_SPACING = 30;

            Array.from(folderGroups.entries()).forEach(([folderName, folderFiles], folderIndex) => {
                const col = folderIndex % COLUMNS;
                const row = Math.floor(folderIndex / COLUMNS);
                const rowsInFolder = Math.ceil(folderFiles.length / filesPerRow);
                const folderHeight = Math.max(120, rowsInFolder * 90 + 70);
                const folderX = col * (FOLDER_WIDTH + FOLDER_SPACING);
                const folderY = row * (folderHeight + FOLDER_SPACING);

                // Folder background
                result.push({
                    id: `folder-${folderName}`,
                    type: "clusterBg",
                    position: { x: folderX, y: folderY },
                    data: {
                        label: folderName,
                        color: "#7D9645",
                        fileCount: folderFiles.length,
                        folderPath: folderName,
                    },
                    style: { width: FOLDER_WIDTH, height: folderHeight, zIndex: -1 },
                    draggable: false,
                    selectable: false,
                });

                // Files inside folder
                folderFiles.forEach((file, fileIdx) => {
                    const semanticColor = getClusterColor(file.cluster_label);
                    const fCol = fileIdx % filesPerRow;
                    const fRow = Math.floor(fileIdx / filesPerRow);
                    const fileX = folderX + FOLDER_PADDING + (fCol * (FILE_WIDTH + FILE_SPACING));
                    const fileY = folderY + 60 + (fRow * 90);

                    result.push({
                        id: file.file_path,
                        type: "fileNode",
                        position: { x: fileX, y: fileY },
                        data: {
                            label: file.file_name,
                            metadata: file,
                            clusterColor: semanticColor,
                        },
                        style: { zIndex: 10 }
                    });
                });
            });
        } else if (mode === '3D') {
            // 3D Layered Layout with depth effect
            const FILE_WIDTH = 160;
            const FILE_SPACING = 20;
            const FOLDER_PADDING = 30;
            const filesPerRow = 3;
            const FOLDER_WIDTH = (FILE_WIDTH * filesPerRow) + (FILE_SPACING * (filesPerRow - 1)) + (FOLDER_PADDING * 2);
            const DEPTH_OFFSET = 40; // Z-axis simulation

            Array.from(folderGroups.entries()).forEach(([folderName, folderFiles], folderIndex) => {
                const depthLayer = folderIndex % 3; // Create 3 depth layers
                const col = Math.floor(folderIndex / 3) % 2;
                const row = Math.floor(folderIndex / 6);
                
                const rowsInFolder = Math.ceil(folderFiles.length / filesPerRow);
                const folderHeight = Math.max(140, rowsInFolder * 100 + 80);
                
                // Apply depth offset for 3D effect
                const folderX = col * (FOLDER_WIDTH + 60) + (depthLayer * DEPTH_OFFSET);
                const folderY = row * (folderHeight + 60) + (depthLayer * DEPTH_OFFSET);
                const scale = 1 - (depthLayer * 0.1); // Smaller for further layers

                // Folder background with 3D effect
                result.push({
                    id: `folder-${folderName}`,
                    type: "clusterBg",
                    position: { x: folderX, y: folderY },
                    data: {
                        label: folderName,
                        color: "#7D9645",
                        fileCount: folderFiles.length,
                        folderPath: folderName,
                    },
                    style: { 
                        width: FOLDER_WIDTH * scale, 
                        height: folderHeight * scale, 
                        zIndex: -depthLayer,
                        opacity: 1 - (depthLayer * 0.15),
                        transform: `scale(${scale})`,
                    },
                    draggable: false,
                    selectable: false,
                });

                // Files with 3D depth
                folderFiles.forEach((file, fileIdx) => {
                    const semanticColor = getClusterColor(file.cluster_label);
                    const fCol = fileIdx % filesPerRow;
                    const fRow = Math.floor(fileIdx / filesPerRow);
                    const fileX = folderX + FOLDER_PADDING + (fCol * (FILE_WIDTH + FILE_SPACING)) * scale;
                    const fileY = folderY + 70 * scale + (fRow * 100 * scale);

                    result.push({
                        id: file.file_path,
                        type: "fileNode",
                        position: { x: fileX, y: fileY },
                        data: {
                            label: file.file_name,
                            metadata: file,
                            clusterColor: semanticColor,
                        },
                        style: { 
                            zIndex: 10 - depthLayer,
                            opacity: 1 - (depthLayer * 0.1),
                            transform: `scale(${scale})`,
                        }
                    });
                });
            });
        } else if (mode === 'Tree') {
            // Tree/Hierarchy Layout with SEFS_ROOT as root
            const NODE_WIDTH = 200;
            const LEVEL_HEIGHT = 180;
            const SIBLING_SPACING = 40;
            const ROOT_HEIGHT = 100;
            
            // Add SEFS_ROOT as root node
            result.push({
                id: 'root-sefs',
                type: "clusterBg",
                position: { x: 400, y: 20 },
                data: {
                    label: "SEFS_ROOT",
                    color: "#3b82f6",
                    fileCount: files.length,
                },
                style: { 
                    width: 280, 
                    height: 80, 
                    zIndex: 1,
                    background: 'linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%)',
                    border: '2px solid #60a5fa',
                    borderRadius: '12px',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                },
                draggable: false,
                selectable: false,
            });

            let currentX = 50;
            Array.from(folderGroups.entries()).forEach(([folderName, folderFiles], folderIndex) => {
                const folderWidth = Math.max(NODE_WIDTH, folderFiles.length * 180);
                const folderY = ROOT_HEIGHT + 50;
                
                // Folder at second level
                result.push({
                    id: `folder-${folderName}`,
                    type: "clusterBg",
                    position: { x: currentX, y: folderY },
                    data: {
                        label: folderName,
                        color: "#7D9645",
                        fileCount: folderFiles.length,
                        folderPath: folderName,
                    },
                    style: { width: NODE_WIDTH, height: 80, zIndex: 1 },
                    draggable: false,
                    selectable: false,
                });

                // Files below folder in tree structure
                folderFiles.forEach((file, fileIdx) => {
                    const semanticColor = getClusterColor(file.cluster_label);
                    const fileX = currentX + (fileIdx * (NODE_WIDTH + 20)) - ((folderFiles.length - 1) * (NODE_WIDTH + 20) / 2);
                    const fileY = folderY + LEVEL_HEIGHT;

                    result.push({
                        id: file.file_path,
                        type: "fileNode",
                        position: { x: fileX, y: fileY },
                        data: {
                            label: file.file_name,
                            metadata: file,
                            clusterColor: semanticColor,
                        },
                        style: { zIndex: 10 }
                    });
                });

                currentX += folderWidth + SIBLING_SPACING;
            });
        }

        return result;
    }, [files, clusters, mode]);

    // Generate edges for Tree mode (hierarchical connections)
    const edges = useMemo(() => {
        if (mode !== 'Tree') return [];

        const result: any[] = [];
        
        // Group files by folder
        const folderGroups = new Map<string, FileMetadata[]>();
        files.forEach(f => {
            const folder = f.current_folder || 'SEFS_ROOT';
            if (!folderGroups.has(folder)) {
                folderGroups.set(folder, []);
            }
            folderGroups.get(folder)!.push(f);
        });

        // Create edges from root to folders
        folderGroups.forEach((_, folderName) => {
            result.push({
                id: `edge-root-${folderName}`,
                source: 'root-sefs',
                target: `folder-${folderName}`,
                type: 'smoothstep',
                animated: false,
                style: { stroke: '#60a5fa', strokeWidth: 2 }
            });
        });

        // Create edges from folders to files
        folderGroups.forEach((folderFiles, folderName) => {
            folderFiles.forEach(file => {
                result.push({
                    id: `edge-folder-${file.file_path}`,
                    source: `folder-${folderName}`,
                    target: file.file_path,
                    type: 'smoothstep',
                    animated: false,
                    style: { stroke: '#7D9645', strokeWidth: 1.5 }
                });
            });
        });

        return result;
    }, [files, mode]);

    const [confirmFile, setConfirmFile] = useState<FileMetadata | null>(null);
    const [previewFile, setPreviewFile] = useState<FileMetadata | null>(null);

    const onNodeClick = useCallback((_: React.MouseEvent, node: Node) => {
        if (node.type === 'fileNode') {
            setConfirmFile(node.data.metadata as FileMetadata);
        }
    }, []);

    const handleConfirmOpen = useCallback(() => {
        if (confirmFile) {
            console.log("[GRAPH] Preparing Preview for:", confirmFile.file_path);

            // Normalize path for URL
            const normalizedPath = confirmFile.file_path.replace(/\\/g, '/');
            const searchPattern = '/SEFS_ROOT/';
            const rootIndex = normalizedPath.toUpperCase().indexOf(searchPattern.toUpperCase());

            let relativePath = '';
            if (rootIndex !== -1) {
                relativePath = normalizedPath.substring(rootIndex + searchPattern.length);
            } else {
                relativePath = confirmFile.file_name;
            }

            // Use the dedicated preview API with query param to avoid routing issues
            const previewUrl = `http://localhost:8000/api/preview?path=${encodeURIComponent(relativePath)}`;

            // We store the full metadata so the iframe/preview logic can decide how to render
            setPreviewFile({
                ...confirmFile,
                file_path: previewUrl // Temporarily override path with the preview URL for the iframe
            });
            setConfirmFile(null);
        }
    }, [confirmFile]);

    const onInit = useCallback(() => {
        console.log("[GRAPH] React Flow initialized");
    }, []);

    // For 3D and Force modes, use special renderers
    if (mode === '3D') {
        return (
            <div className="h-full w-full relative">
                <ThreeDView files={files} />
            </div>
        );
    }

    if (mode === 'Force') {
        return (
            <div className="h-full w-full relative">
                <ForceDirectedGraph files={files} />
            </div>
        );
    }

    if (mode === 'Heatmap') {
        return (
            <div className="h-full w-full relative">
                <HeatmapMatrix files={files} />
            </div>
        );
    }

    // For 2D and Tree modes, use React Flow
    return (
        <div className="h-full w-full relative" style={{ background: '#000000' }}>
            <ReactFlow
                nodes={nodes}
                edges={edges}
                nodeTypes={nodeTypes}
                onInit={onInit}
                onNodeClick={onNodeClick}
                fitView
                fitViewOptions={{ padding: 0.2, maxZoom: 1 }}
                minZoom={0.3}
                maxZoom={2}
                defaultEdgeOptions={{ type: "straight" }}
                proOptions={{ hideAttribution: true }}
            >
                <Background color="#1a1a1a" gap={16} size={0.5} />
            </ReactFlow>

            {/* Confirmation Modal */}
            {confirmFile && (
                <div className="absolute inset-0 z-[60] flex items-center justify-center bg-black/40 backdrop-blur-sm p-4 animate-in fade-in duration-200">
                    <div className="bg-white p-6 rounded-xl shadow-2xl max-w-md w-full border border-olive-200 scale-in-95 animate-in duration-200">
                        <h3 className="text-lg font-bold text-primary-900 mb-2 flex items-center gap-2">
                            <FileText className="w-5 h-5 text-primary-600" />
                            Preview File?
                        </h3>
                        <p className="text-neutral-600 mb-6 px-1">
                            Do you want to preview <span className="font-semibold text-primary-800 break-all">{confirmFile.file_name}</span>?
                        </p>
                        <div className="flex justify-end gap-3">
                            <button
                                onClick={() => setConfirmFile(null)}
                                className="px-4 py-2 text-neutral-600 hover:bg-neutral-100 rounded-lg font-medium transition-colors"
                            >
                                Cancel
                            </button>
                            <button
                                onClick={handleConfirmOpen}
                                className="px-4 py-2 bg-primary-600 text-white hover:bg-primary-700 rounded-lg shadow-md font-medium transition-colors flex items-center gap-2"
                            >
                                <span className="text-sm">Preview</span>
                            </button>
                        </div>
                    </div>
                </div>
            )}

            {/* Iframe Preview Modal */}
            {previewFile && (
                <div className="absolute inset-0 z-[100] flex flex-col items-center justify-center bg-black/60 backdrop-blur-md p-8 animate-in fade-in zoom-in-95 duration-300">
                    <div className="bg-white w-full h-full rounded-2xl shadow-2xl overflow-hidden flex flex-col relative">
                        {/* Header bar for preview */}
                        <div className="bg-neutral-50 px-6 py-4 border-b flex items-center justify-between">
                            <h3 className="text-lg font-bold text-neutral-800 truncate pr-8">
                                {previewFile.extension.toLowerCase() === '.docx' ? 'Word Document Preview' : 'File Preview'}: {previewFile.file_name}
                            </h3>
                            <button
                                onClick={() => setPreviewFile(null)}
                                className="p-2 hover:bg-neutral-200 rounded-full transition-all group"
                                title="Close Preview"
                            >
                                <div className="text-neutral-500 font-bold px-4 hover:text-neutral-900 transition-colors">Close</div>
                            </button>
                        </div>

                        {/* The Content Area */}
                        <div className="flex-1 bg-neutral-100 relative overflow-hidden">
                            {previewFile.extension.toLowerCase() === '.docx' ? (
                                <div className="p-12 h-full overflow-auto">
                                    <div className="max-w-3xl mx-auto bg-white shadow-sm border border-neutral-200 p-10 min-h-full font-serif text-lg leading-relaxed text-neutral-800 whitespace-pre-wrap">
                                        <div className="border-b-2 border-primary-100 pb-4 mb-6 italic text-neutral-500 text-sm flex items-center gap-2">
                                            <FileText className="w-4 h-4" /> SEFS Semantic Content Extraction
                                        </div>
                                        {previewFile.text_preview || "No text content extracted from this document."}
                                        {previewFile.text_preview && previewFile.text_preview.length >= 200 && (
                                            <div className="mt-8 pt-4 border-t border-dotted border-neutral-300 text-center text-neutral-400 text-xs italic">
                                                (Preview limited to initial semantic extract)
                                            </div>
                                        )}
                                    </div>
                                </div>
                            ) : (
                                <iframe
                                    src={previewFile.file_path}
                                    className="w-full h-full border-none shadow-inner"
                                    title="File Content Preview"
                                />
                            )}
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
};

export default SemanticGraph;
