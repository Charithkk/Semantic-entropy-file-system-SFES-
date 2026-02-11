# SEFS - Semantic Entropy File System
## Project Manifesto & Technical Documentation

This document provides a consolidated overview of the SEFS project architecture, agents, tech stack, and core logic—designed for use in technical presentations (PPT) and system documentation.

---

### 1. Executive Summary
**SEFS** is an AI-native file management system that replaces traditional hierarchical storage with **Semantic Organization**. Instead of users manually sorting files, SEFS uses Deep Learning to understand document content, project them into a 2D "Neural Space," and automatically reorganize the physical disk structure based on conceptual similarity.

---

### 2. The Multi-Agent Architecture (The Intelligence)
The system is built on a distributed agent architecture, where each "Agent" owns a specific cognitive task:

| Agent | Responsibility | How it Works |
| :--- | :--- | :--- |
| **Semantic Agent** | **Content Extraction** | Uses `PyMuPDF` and `python-docx` to "read" files. It then uses the `all-MiniLM-L6-v2` transformer model to generate a **384-dimensional vector** representing the file's meaning. |
| **Clustering Agent** | **Conceptual Grouping** | Analyzes the "Semantic Distance" between all files. It uses unsupervised learning to identify natural groups (clusters) and determines if a file is an "outlier" or belongs to a specific topic. |
| **Folder Agent** | **Physical Organization** | The "Hands" of the system. It handles actual disk I/O. When a user clicks "Organize," it generates folder names based on cluster centroids and moves files into their new semantic homes. |
| **Integrity Agent** | **System Heath** | Monitors the relationship between the Virtual Graph and the Physical Disk. It ensures that if a file is moved manually, the AI state is updated without losing semantic context. |
| **Drift Agent** | **Concept Evolution** | Detects when a folder's content is "drifting" (e.g., a "Finance" folder slowly filling up with "Travel" receipts) and suggests a re-clustering to maintain order. |

---

### 3. Full Technical Stack
#### **Backend (The Engine)**
*   **Language:** Python 3.12
*   **Framework:** FastAPI (Asynchronous REST API)
*   **Environment:** Virtual Environment (venv) for dependency isolation
*   **Real-time engine:** `watchdog` (OS-level file monitoring)
*   **Communication:** WebSockets (`websockets` library) for instant UI updates

#### **AI/ML Models (The Brain)**
*   **Embeddings:** `Sentence-Transformers` (**all-MiniLM-L6-v2**) - A state-of-the-art model for mapping sentences/paragraphs to a dense vector space.
*   **Dimensionality Reduction:** `UMAP` (Uniform Manifold Approximation) - Reduces 384D AI vectors to 2D coordinates for the visual graph.
*   **Clustering:** Euclidean Distance Thresholding on normalized semantic vectors.

#### **Frontend (The Interface)**
*   **Language:** TypeScript + React 19
*   **Visualization:** `React Flow` (xyflow) for the interactive node-based graph.
*   **Styling:** Tailwind CSS (Custom "Olive & Slate" premium theme).
*   **Animations:** Framer Motion for modal transitions and "Neural" movement effects.

---

### 4. Key Pipeline & Workflow
1.  **Ingestion:** A file is dropped into `SEFS_ROOT`.
2.  **Processing (Semantic Agent):** Content is extracted and embedded into a high-dimensional vector.
3.  **Mapping (Projection Service):** UMAP projects this vector into X/Y coordinates on the graph.
4.  **Clustering (Clustering Agent):** The file is grouped with conceptually similar neighbors.
5.  **Visualization:** The UI receives a WebSocket packet and renders a new "Neural Node."
6.  **Action (Folder Agent):** User triggers "Organize Files"; files move from many folders into one semantic folder (e.g., `Models_Confidential`).

---

### 5. Unique Innovations for the Presentation
*   **In-App Semantic Reader:** A built-in previewer that allows users to view PDF and TXT files within the dashboard using an iframe, and a custom text reader for Word documents to prevent accidental downloads.
*   **Neural Graph Interactivity:** Users can hover over semantic clusters to see visual boundaries and click any node to enter the "Preview Modal."
*   **Deterministic Stability:** Uses `random_state` seeds in AI models to ensure that while the learning is "Deep," the visual layout remains stable and professional for the user.

---
**Created for SEFS Project Presentation - 2026**
