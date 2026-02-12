import React, { useState } from 'react';
import type { FileMetadata } from '../types/file';
import { Folder, FileText, ChevronRight, ChevronDown } from 'lucide-react';

// Define the structure for our tree nodes
interface TreeNode {
  name: string;
  type: 'folder' | 'file';
  path: string;
  children?: TreeNode[];
}

// Helper function to build the tree from a flat list of files
const buildFileTree = (files: FileMetadata[]): TreeNode => {
  const root: TreeNode = { name: 'SEFS_ROOT', type: 'folder', path: 'SEFS_ROOT', children: [] };

  // A map to quickly find folder nodes
  const folderMap: { [key: string]: TreeNode } = { 'SEFS_ROOT': root };

  files.forEach(file => {
    // 'current_folder' is the relative path from SEFS_ROOT, e.g., "food" or "sports/training"
    const pathParts = file.current_folder.split(/[\\/]/).filter(p => p);
    let currentLevel = root;

    // Create parent folders if they don't exist
    let builtPath = 'SEFS_ROOT';
    pathParts.forEach(part => {
      builtPath = `${builtPath}/${part}`;
      let childNode = folderMap[builtPath];
      if (!childNode) {
        childNode = { name: part, type: 'folder', path: builtPath, children: [] };
        currentLevel.children!.push(childNode);
        folderMap[builtPath] = childNode;
      }
      currentLevel = childNode;
    });

    // Add the file node
    currentLevel.children!.push({
      name: file.file_name,
      type: 'file',
      path: file.file_path,
    });
  });

  // Sort children alphabetically (folders first, then files)
  const sortChildren = (node: TreeNode) => {
    if (node.children) {
      node.children.sort((a, b) => {
        if (a.type === b.type) return a.name.localeCompare(b.name);
        return a.type === 'folder' ? -1 : 1;
      });
      node.children.forEach(sortChildren);
    }
  };

  sortChildren(root);
  return root;
};

// Recursive component to render a single node in the tree
const TreeNodeDisplay: React.FC<{ node: TreeNode }> = ({ node }) => {
  const [isOpen, setIsOpen] = useState(true); // Folders start open

  if (node.type === 'folder') {
    return (
      <li className="my-1">
        <div
          className="flex items-center cursor-pointer py-1 px-2 rounded hover:bg-olive-100"
          onClick={() => setIsOpen(!isOpen)}
        >
          {isOpen ? <ChevronDown className="w-4 h-4 mr-1 text-gray-500" /> : <ChevronRight className="w-4 h-4 mr-1 text-gray-500" />}
          <Folder className="w-5 h-5 text-accent-600 mr-2" />
          <span className="font-semibold text-primary-700">{node.name}</span>
        </div>
        {isOpen && (
          <ul className="pl-4 border-l border-olive-200 ml-2">
            {node.children?.map(child => <TreeNodeDisplay key={child.path} node={child} />)}
          </ul>
        )}
      </li>
    );
  }

  // It's a file
  return (
    <li className="flex items-center py-1 px-2">
      <FileText className="w-4 h-4 text-primary-600 mr-2 ml-1" />
      <span className="text-sm text-neutral-700">{node.name}</span>
    </li>
  );
};


interface FolderTreeProps {
  files: FileMetadata[];
}

const FolderTree: React.FC<FolderTreeProps> = ({ files }) => {
  const fileTree = buildFileTree(files);

  return (
    <div className="p-4 h-full overflow-y-auto">
      <h2 className="text-lg font-bold text-primary-800 mb-4">File Explorer</h2>
      <ul>
        <TreeNodeDisplay node={fileTree} />
      </ul>
    </div>
  );
};

export default FolderTree;
