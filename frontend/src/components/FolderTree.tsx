/**
 * SEFS Folder Tree Sidebar
 * Displays real-time folder structure with lucide-react icons
 */

import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Folder, FolderClosed, FolderOpen, FileText, File, ChevronRight, ChevronDown } from 'lucide-react';
import type { FileMetadata, ClusterInfo } from '../types/file';

interface FolderTreeProps {
    files: FileMetadata[];
    clusters: ClusterInfo[];
}

const FolderTree: React.FC<FolderTreeProps> = ({ files }) => {
    // Top-level state: Is SEFS_ROOT expanded?
    const [isRootExpanded, setIsRootExpanded] = useState(true);
    // Subfolder expansion state
    const [expandedFolders, setExpandedFolders] = useState<Set<string>>(new Set());

    // 1. Group files: Root files vs Subfolder files
    const rootFiles: FileMetadata[] = [];
    const subFolderMap = new Map<string, FileMetadata[]>();

    files.forEach(file => {
        const folderName = file.current_folder;
        // Check if file is directly in SEFS_ROOT
        if (folderName === 'SEFS_ROOT' || !folderName) {
            rootFiles.push(file);
        } else {
            // It's in a subfolder
            if (!subFolderMap.has(folderName)) {
                subFolderMap.set(folderName, []);
            }
            subFolderMap.get(folderName)!.push(file);
        }
    });

    const subFolders = Array.from(subFolderMap.entries()).sort(([a], [b]) => a.localeCompare(b));
    const totalFolders = subFolders.length + 1; // Root + subfolders

    const toggleSubFolder = (folderName: string, e: React.MouseEvent) => {
        e.stopPropagation();
        const newExpanded = new Set(expandedFolders);
        if (newExpanded.has(folderName)) {
            newExpanded.delete(folderName);
        } else {
            newExpanded.add(folderName);
        }
        setExpandedFolders(newExpanded);
    };

    const getFileIcon = (extension: string) => {
        if (extension === '.pdf' || extension === '.docx' || extension === '.txt') return FileText;
        return File;
    };

    return (
        <div className="h-full bg-white border-r border-olive-200 flex flex-col font-sans">
            {/* Header */}
            <div className="px-4 py-3 border-b border-olive-100 bg-olive-50">
                <h2 className="text-xs font-bold text-primary-800 uppercase tracking-widest flex items-center gap-2">
                    <Folder className="w-4 h-4 text-primary-600" />
                    File Explorer
                </h2>
            </div>

            {/* Tree Content */}
            <div className="flex-1 overflow-y-auto p-2">
                {/* ROOT FOLDER NODE */}
                <div className="select-none">
                    <div
                        onClick={() => setIsRootExpanded(!isRootExpanded)}
                        className="flex items-center gap-2 px-2 py-1.5 rounded-lg cursor-pointer hover:bg-olive-50 transition-colors group"
                    >
                        {isRootExpanded ? (
                            <ChevronDown className="w-4 h-4 text-primary-600" />
                        ) : (
                            <ChevronRight className="w-4 h-4 text-neutral-400" />
                        )}
                        <FolderOpen className="w-5 h-5 text-primary-700 fill-primary-100" />
                        <span className="text-sm font-bold text-primary-900">SEFS_ROOT</span>
                        <span className="ml-auto text-xs font-medium text-primary-600 bg-primary-100 px-2 py-0.5 rounded-full">
                            {files.length}
                        </span>
                    </div>

                    {/* ROOT CONTENT */}
                    {isRootExpanded && (
                        <div className="ml-4 pl-2 border-l-2 border-olive-100 mt-1 space-y-1">

                            {/* 1. SUBFOLDERS */}
                            {subFolders.map(([folderName, folderFiles]) => {
                                const isExpanded = expandedFolders.has(folderName);
                                return (
                                    <div key={folderName} className="mt-1">
                                        <div
                                            onClick={(e) => toggleSubFolder(folderName, e)}
                                            className="flex items-center gap-2 px-2 py-1.5 rounded-md cursor-pointer hover:bg-olive-50 group transition-colors"
                                        >
                                            {isExpanded ? (
                                                <ChevronDown className="w-3.5 h-3.5 text-accent-600" />
                                            ) : (
                                                <ChevronRight className="w-3.5 h-3.5 text-neutral-400 group-hover:text-accent-600" />
                                            )}
                                            {isExpanded ? (
                                                <FolderOpen className="w-4 h-4 text-accent-600" />
                                            ) : (
                                                <FolderClosed className="w-4 h-4 text-accent-600" />
                                            )}
                                            <span className="text-sm font-medium text-neutral-700 group-hover:text-accent-800">
                                                {folderName}
                                            </span>
                                            <span className="ml-auto text-xs text-neutral-500">
                                                {folderFiles.length}
                                            </span>
                                        </div>

                                        {/* SUBFOLDER FILES */}
                                        {isExpanded && (
                                            <div className="ml-4 pl-2 border-l border-olive-100 mt-0.5 space-y-0.5 overflow-hidden">
                                                <AnimatePresence mode='popLayout'>
                                                    {folderFiles.map((file) => {
                                                        const Icon = getFileIcon(file.extension);
                                                        return (
                                                            <motion.div
                                                                layout
                                                                initial={{ opacity: 0, x: -10 }}
                                                                animate={{ opacity: 1, x: 0 }}
                                                                exit={{ opacity: 0, x: 10 }}
                                                                transition={{ duration: 0.2 }}
                                                                key={file.file_path}
                                                                className="flex items-center gap-2 px-2 py-1 rounded hover:bg-accent-50 cursor-default group"
                                                            >
                                                                <Icon className="w-3.5 h-3.5 text-neutral-400 group-hover:text-accent-600" />
                                                                <span className="text-xs text-neutral-600 group-hover:text-neutral-900 truncate">
                                                                    {file.file_name}
                                                                </span>
                                                            </motion.div>
                                                        );
                                                    })}
                                                </AnimatePresence>
                                            </div>
                                        )}
                                    </div>
                                );
                            })}

                            {/* 2. ROOT FILES */}
                            <AnimatePresence mode='popLayout'>
                                {rootFiles.map((file) => {
                                    const Icon = getFileIcon(file.extension);
                                    return (
                                        <motion.div
                                            layout
                                            initial={{ opacity: 0, x: -10 }}
                                            animate={{ opacity: 1, x: 0 }}
                                            exit={{ opacity: 0, x: 10 }}
                                            transition={{ duration: 0.2 }}
                                            key={file.file_path}
                                            className="flex items-center gap-2 px-2 py-1.5 rounded hover:bg-primary-50 cursor-default group ml-2"
                                        >
                                            <Icon className="w-3.5 h-3.5 text-neutral-400 group-hover:text-primary-600" />
                                            <span className="text-sm text-neutral-600 group-hover:text-neutral-900 truncate">
                                                {file.file_name}
                                            </span>
                                        </motion.div>
                                    );
                                })}
                            </AnimatePresence>
                        </div>
                    )}
                </div>
            </div>

            {/* Footer */}
            <div className="px-4 py-2 border-t border-olive-200 bg-olive-50 text-xs text-neutral-500 flex justify-between">
                <span>Folders: <strong className="text-primary-700">{totalFolders}</strong></span>
                <span>Items: <strong className="text-primary-700">{files.length}</strong></span>
            </div>
        </div>
    );
};

export default FolderTree;
