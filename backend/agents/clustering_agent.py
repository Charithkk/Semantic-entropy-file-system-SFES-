"""
SEFS Clustering Agent
Responsible for grouping files into semantic clusters using Agglomerative Clustering.
"""

import numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.preprocessing import normalize
from services.vector_store import VectorStore
from services.projection_service import ProjectionService
from config import Config
from typing import Dict, List, Tuple
from collections import Counter
import re


class ClusteringAgent:
    """
    Clusters files based on semantic similarity of their embeddings.
    
    Uses Agglomerative Clustering with cosine distance.
    Recalculates clusters every time files change.
    """

    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self._labels: Dict[str, int] = {}  # file_path -> cluster_label
        self._cluster_names: Dict[int, str] = {}  # cluster_id -> name
        self._coords_2d: Dict[str, Tuple[float, float]] = {}  # file_path -> (x, y)
        self._coords_3d: Dict[str, Tuple[float, float, float]] = {}  # file_path -> (x, y, z)
        print("[CLUSTERING_AGENT] Initialized")

    def recluster(self) -> Dict[str, int]:
        """
        Recalculate clusters for all files in the vector store.
        
        Returns:
            Dictionary mapping file_path → cluster_label
        """
        paths, embeddings = self.vector_store.get_all_embeddings()

        if len(paths) == 0:
            self._labels = {}
            self._cluster_names = {}
            self._coords_2d = {}
            self._coords_3d = {}
            return {}

        # 1. EMBEDDING NORMALIZATION (L2)
        # Required for cosine distance to work correctly with AgglomerativeClustering
        if len(embeddings) > 0:
            embeddings = normalize(embeddings, norm='l2')

        # Minimum Stability Check
        if len(paths) < Config.MIN_CLUSTER_SIZE:
             print(f"[CLUSTERING_AGENT] Not enough files to cluster ({len(paths)} < {Config.MIN_CLUSTER_SIZE}). Treating as single cluster.")
             labels = np.zeros(len(paths), dtype=int)
        else:
            # 2. AGGLOMERATIVE CLUSTERING CONFIGURATION
            try:
                distance_threshold = Config.DISTANCE_THRESHOLD
                print(f"[CLUSTERING_AGENT] Clustering {len(paths)} files with threshold={distance_threshold}...")

                clustering = AgglomerativeClustering(
                    n_clusters=None,
                    distance_threshold=distance_threshold,
                    metric="cosine",
                    linkage="average"  # 'average' works well with cosine
                )
                labels = clustering.fit_predict(embeddings)

            except Exception as e:
                print(f"[CLUSTERING_AGENT] Clustering failed: {e}")
                # Fallback to single cluster
                labels = np.zeros(len(paths), dtype=int)

        # Store labels
        self._labels = {path: int(label) for path, label in zip(paths, labels)}

        # 3. FOLDER NAMING IMPROVEMENT
        unique_labels = set(labels)
        self._cluster_names = {}
        
        print(f"\n[CLUSTERING_AGENT] === CLUSTER ASSIGNMENTS ===")
        for label in unique_labels:
            cluster_paths = [p for p, l in self._labels.items() if l == label]
            
            # Generate meaningul name
            cluster_name = self._generate_cluster_name(int(label), cluster_paths)
            self._cluster_names[int(label)] = cluster_name
            
            print(f"  Cluster {label} ({cluster_name}): {len(cluster_paths)} files")
            for p in cluster_paths:
                print(f"    - {p.split('\\')[-1].split('/')[-1]}")
        print("===========================================\n")

        # Generate 2D and 3D projections for different visualization modes
        try:
            coords_2d = ProjectionService.project_2d(embeddings)
            self._coords_2d = {
                path: (float(coords_2d[i][0]), float(coords_2d[i][1]))
                for i, path in enumerate(paths)
            }
            
            # Generate 3D coordinates for immersive flythrough
            coords_3d = ProjectionService.project_3d(embeddings)
            self._coords_3d = {
                path: (float(coords_3d[i][0]), float(coords_3d[i][1]), float(coords_3d[i][2]))
                for i, path in enumerate(paths)
            }
            print(f"[CLUSTERING_AGENT] Generated 2D and 3D projections for {len(paths)} files")
        except Exception as e:
            print(f"[CLUSTERING_AGENT] Projection failed: {e}")
            # Fallback layout
            self._coords_2d = {path: (float(i * 50), float(i % 5 * 50)) for i, path in enumerate(paths)}
            self._coords_3d = {path: (float(i), float(i % 5), float(i // 5)) for i, path in enumerate(paths)}

        return self._labels

    def _generate_cluster_name(self, label: int, file_paths: list) -> str:
        """Generate a human-readable cluster name from file contents and names."""
        
        # Strategy 1: Extract keywords from filenames (often most descriptive)
        filename_words = []
        for path in file_paths:
            filename = path.split('\\')[-1].split('/')[-1].replace('.txt', '').replace('.pdf', '').replace('.docx', '')
            # Split by underscore or space
            parts = re.split(r'[_\s]+', filename)
            filename_words.extend([p.lower() for p in parts if len(p) >= 3])
        
        # Strategy 2: Extract keywords from file content
        all_text = ""
        for path in file_paths[:5]:
            text = self.vector_store.get_text(path)
            if text:
                # Take first 2000 chars for better context
                all_text += " " + text[:2000]
        
        # Extract words from content
        content_words = re.findall(r'\b[a-zA-Z]{3,}\b', all_text.lower())
        
        # Minimal stopwords - keep domain-specific terms
        stop_words = {
            "the", "and", "is", "in", "to", "of", "a", "an", "for", "on", "with", "as", "by", "at",
            "from", "this", "that", "are", "was", "were", "have", "has", "had", "will", "can", "but"
        }
        
        # Combine filename and content keywords (filename words get priority)
        all_keywords = []
        
        # Filename keywords (high priority - count them twice)
        filename_keywords = [w for w in filename_words if w not in stop_words]
        all_keywords.extend(filename_keywords)
        all_keywords.extend(filename_keywords)  # Double weight
        
        # Content keywords
        content_keywords = [w for w in content_words if w not in stop_words and len(w) > 3]
        all_keywords.extend(content_keywords)
        
        if not all_keywords:
            return f"Cluster_{label}"

        # Get top 2 most common meaningful words
        common = Counter(all_keywords).most_common(3)
        
        # Filter out generic words that slipped through
        generic = {'file', 'document', 'text', 'content', 'data', 'system', 'guide', 'tips'}
        common = [(word, count) for word, count in common if word not in generic]
        
        if not common:
            return f"Cluster_{label}"
        
        # Take top 2
        common = common[:2]
        
        # Take top 2
        common = common[:2]
        
        # Formulate name with better capitalization
        name_parts = [word.capitalize() for word, count in common]
        folder_name = "_".join(name_parts)
        
        # Sanitize for filesystem safety
        folder_name = re.sub(r'[<>:"/\\|?*]', '', folder_name)
        
        # Ensure uniqueness if name is too short
        if len(folder_name) < 3:
            folder_name = f"{folder_name}_{label}"
        
        return folder_name

    def get_label(self, file_path: str) -> int:
        """Get cluster label for a file."""
        return self._labels.get(file_path, -1)

    def get_cluster_name(self, label: int) -> str:
        """Get human-readable cluster name."""
        return self._cluster_names.get(label, f"Cluster_{label}")

    def get_coords(self, file_path: str) -> Tuple[float, float]:
        """Get 2D projection coordinates for a file."""
        return self._coords_2d.get(file_path, (0.0, 0.0))
    
    def get_coords_3d(self, file_path: str) -> Tuple[float, float, float]:
        """Get 3D projection coordinates for a file."""
        return self._coords_3d.get(file_path, (0.0, 0.0, 0.0))

    def get_all_labels(self) -> Dict[str, int]:
        """Get all file → cluster label mappings."""
        return self._labels.copy()

    def get_cluster_info(self) -> List[dict]:
        """Get info about all clusters."""
        clusters = []
        for label, name in self._cluster_names.items():
            member_paths = [p for p, l in self._labels.items() if l == label]
            clusters.append({
                "id": label,
                "name": name,
                "file_count": len(member_paths),
                "files": [p.split("\\")[-1].split("/")[-1] for p in member_paths]
            })
        return clusters
