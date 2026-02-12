"""
SEFS Projection Service
Uses UMAP to reduce high-dimensional embeddings to 2D/3D for visualization.
"""

import numpy as np
from typing import List, Tuple


class ProjectionService:
    """Projects high-dimensional embeddings to 2D/3D using UMAP."""

    @staticmethod
    def project_2d(embeddings: np.ndarray) -> np.ndarray:
        """
        Project embeddings to 2D space using UMAP.
        Falls back to random projection if UMAP fails or too few samples.
        
        Args:
            embeddings: (N, D) array of embeddings
            
        Returns:
            (N, 2) array of 2D coordinates
        """
        n_samples = len(embeddings)

        if n_samples == 0:
            return np.array([])

        if n_samples == 1:
            return np.array([[0.0, 0.0]])

        try:
            import umap
            n_neighbors = min(15, n_samples - 1)
            n_neighbors = max(2, n_neighbors)

            reducer = umap.UMAP(
                n_components=2,
                n_neighbors=n_neighbors,
                min_dist=0.1,
                metric="cosine",
                random_state=42
            )
            coords = reducer.fit_transform(embeddings)

            # Normalize to [0, 1] range then scale to reasonable graph coords
            coords = ProjectionService._normalize(coords)
            return coords

        except Exception as e:
            print(f"[PROJECTION] UMAP failed: {e}. Using PCA fallback.")
            return ProjectionService._pca_fallback(embeddings)

    @staticmethod
    def project_3d(embeddings: np.ndarray) -> np.ndarray:
        """
        Project embeddings to 3D space using UMAP for immersive flythrough visualization.
        
        Args:
            embeddings: (N, D) array of embeddings
            
        Returns:
            (N, 3) array of 3D coordinates
        """
        n_samples = len(embeddings)

        if n_samples == 0:
            return np.array([])

        if n_samples == 1:
            return np.array([[0.0, 0.0, 0.0]])

        try:
            import umap
            n_neighbors = min(15, n_samples - 1)
            n_neighbors = max(2, n_neighbors)

            reducer = umap.UMAP(
                n_components=3,  # 3D projection
                n_neighbors=n_neighbors,
                min_dist=0.1,
                metric="cosine",
                random_state=42
            )
            coords = reducer.fit_transform(embeddings)

            # Normalize to [-1, 1] range for 3D space
            coords = ProjectionService._normalize_3d(coords)
            return coords

        except Exception as e:
            print(f"[PROJECTION] 3D UMAP failed: {e}. Using PCA fallback.")
            return ProjectionService._pca_fallback_3d(embeddings)

    @staticmethod
    def _normalize(coords: np.ndarray) -> np.ndarray:
        """Normalize 2D coordinates to a reasonable range for visualization."""
        if len(coords) <= 1:
            return coords
        
        mins = coords.min(axis=0)
        maxs = coords.max(axis=0)
        ranges = maxs - mins
        
        # Avoid division by zero
        ranges[ranges == 0] = 1.0
        
        normalized = (coords - mins) / ranges
        # Scale to 800x600 canvas with padding
        scaled = normalized * np.array([700, 500]) + np.array([50, 50])
        return scaled

    @staticmethod
    def _pca_fallback(embeddings: np.ndarray) -> np.ndarray:
        """Simple PCA-based 2D projection as fallback."""
        from sklearn.decomposition import PCA
        
        n_components = min(2, embeddings.shape[1], embeddings.shape[0])
        pca = PCA(n_components=n_components, random_state=42)
        coords = pca.fit_transform(embeddings)
        
        if coords.shape[1] == 1:
            coords = np.column_stack([coords, np.zeros(len(coords))])
        
        return ProjectionService._normalize(coords)

    @staticmethod
    def _normalize_3d(coords: np.ndarray) -> np.ndarray:
        """Normalize 3D coordinates to [-1, 1] range for 3D visualization."""
        if len(coords) <= 1:
            return coords
        
        mins = coords.min(axis=0)
        maxs = coords.max(axis=0)
        ranges = maxs - mins
        
        # Avoid division by zero
        ranges[ranges == 0] = 1.0
        
        # Normalize to [-1, 1] range for 3D space
        normalized = ((coords - mins) / ranges) * 2 - 1
        return normalized

    @staticmethod
    def _pca_fallback_3d(embeddings: np.ndarray) -> np.ndarray:
        """Simple PCA-based 3D projection as fallback."""
        from sklearn.decomposition import PCA
        
        n_components = min(3, embeddings.shape[1], embeddings.shape[0])
        pca = PCA(n_components=n_components, random_state=42)
        coords = pca.fit_transform(embeddings)
        
        # Pad with zeros if needed
        if coords.shape[1] < 3:
            padding = np.zeros((len(coords), 3 - coords.shape[1]))
            coords = np.column_stack([coords, padding])
        
        return ProjectionService._normalize_3d(coords)
