/**
 * SEFS Semantic Graph Component
 * Professional visualization with lucide-react icons
 */

import React, { useCallback, useMemo, useState } from "react";
import { FileText, File } from "lucide-react";
import {
    ReactFlow,
    Background,
    Handle,
    Position,
} from "@xyflow/react";
import type { Node, NodeProps } from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import type { FileMetadata, ClusterInfo } from "../types/file";
import { getClusterColor } from "../types/file";

interface SemanticGraphProps {
    files: FileMetadata[];
    clusters: ClusterInfo[];
}

interface FileNodeData {
    label: string;
    metadata: FileMetadata;
    clusterColor: string;
    [key: string]: unknown;
}

function FileNode({ data }: NodeProps<Node<FileNodeData>>) {
    const meta = data.metadata as FileMetadata;
    const color = data.clusterColor as string;
    const [showTooltip, setShowTooltip] = useState(false);

    const getFileIconInfo = (ext: string) => {
        const extension = ext.toLowerCase();
        if (extension.includes('pdf')) return { Icon: FileText, color: '#ef4444', label: 'PDF', bg: '#fef2f2' };
        if (extension.includes('doc')) return { Icon: FileText, color: '#3b82f6', label: 'DOC', bg: '#eff6ff' };
        if (extension.includes('txt')) return { Icon: FileText, color: '#6b7280', label: 'TXT', bg: '#f9fafb' };
        return { Icon: File, color: '#84cc16', label: 'FILE', bg: '#f7fee7' };
    };

    const { Icon: FileIcon, color: iconColor, label: typeLabel, bg: iconBg } = getFileIconInfo(meta.extension);

    return (
        <div
            className="file-node group bg-white border border-neutral-200 rounded-lg p-3 shadow-sm hover:shadow-md transition-all w-40 overflow-hidden relative"
            style={{ borderTop: `3px solid ${color}` }}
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
    [key: string]: unknown;
}

function ClusterBackground({ data }: NodeProps<Node<ClusterBgData>>) {
    const color = data.color as string;
    const label = data.label as string;

    return (
        <div className="cluster-bg group" style={{ borderColor: color, backgroundColor: `${color}05` }}>
            <div
                className="cluster-label transition-all duration-300 group-hover:scale-105 group-hover:bg-white group-hover:shadow-md"
                style={{ borderColor: color, color, backgroundColor: `${color}15` }}
            >
                {label}
            </div>
        </div>
    );
}

const nodeTypes = {
    fileNode: FileNode,
    clusterBg: ClusterBackground,
};

const SemanticGraph: React.FC<SemanticGraphProps> = ({ files, clusters }) => {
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

        // 2. Layout generic constants
        const FOLDER_WIDTH = 250;
        const PADDING = 20;
        const SPACING = 40;
        const COLUMNS = 3;

        // 3. Create Folder Nodes and File Nodes
        Array.from(folderGroups.entries()).forEach(([folderName, folderFiles], folderIndex) => {
            // Calculate Folder Position (Grid Layout)
            const col = folderIndex % COLUMNS;
            const row = Math.floor(folderIndex / COLUMNS);

            // Calculate height based on file count
            const filesPerRow = 2; // Two files per row inside folder
            const rowsInFolder = Math.ceil(folderFiles.length / filesPerRow);
            const folderHeight = Math.max(100, rowsInFolder * 80 + 60); // Header + rows

            const folderX = col * (FOLDER_WIDTH + SPACING);
            const folderY = row * 400; // Fixed row height for simplicity (or dynamic)

            // Create Folder Background Node
            result.push({
                id: `folder-${folderName}`,
                type: "clusterBg", // Reusing the style for now, acting as folder container
                position: { x: folderX, y: folderY },
                data: {
                    label: folderName, // Cleaner label
                    color: "#7D9645", // Standard Olive for folder structure
                    fileCount: folderFiles.length,
                },
                style: { width: FOLDER_WIDTH, height: folderHeight, zIndex: -1 },
                draggable: false,
                selectable: false,
            });

            // Place Files inside this Folder
            folderFiles.forEach((file, fileIdx) => {
                // Semantic Color (The "Truth")
                const semanticColor = getClusterColor(file.cluster_label);

                // Grid layout inside folder
                const fCol = fileIdx % filesPerRow;
                const fRow = Math.floor(fileIdx / filesPerRow);

                const fileX = folderX + PADDING + (fCol * 100); // 100px width per file slot
                const fileY = folderY + 50 + (fRow * 80);      // Start below header

                result.push({
                    id: file.file_path, // Stable ID
                    type: "fileNode",
                    position: { x: fileX, y: fileY },
                    data: {
                        label: file.file_name,
                        metadata: file,
                        clusterColor: semanticColor, // Color reveals semantic identity
                    },
                    style: { zIndex: 10 }
                });
            });
        });

        return result;
    }, [files, clusters]);

    // Graph no longer needs semantic edges for "folder view", removing them to reduce clutter
    const edges = useMemo(() => [], []);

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

    return (
        <div className="h-full w-full relative">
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
                <Background color="#D7DAC8" gap={16} size={0.5} />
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
