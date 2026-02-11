# 🏗️ SEFS Architecture Diagram

```
╔═══════════════════════════════════════════════════════════════════════════╗
║                          USER INTERACTION LAYER                            ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                            ║
║   📂 File Explorer                              🌐 Web Browser            ║
║   Drop files into                               View semantic graph        ║
║   SEFS_ROOT/                                    http://localhost:5173      ║
║        │                                                   ▲                ║
║        │                                                   │                ║
╚════════│═══════════════════════════════════════════════════│════════════════╝
         │                                                   │
         │                                                   │
         ▼                                                   │
╔═══════════════════════════════════════════════════════════════════════════╗
║                      BACKEND (Python + FastAPI)                            ║
║                      http://localhost:8000                                 ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                            ║
║  ┌──────────────────────────────────────────────────────────────────┐    ║
║  │                         FILE WATCHER                              │    ║
║  │                   👁️ Watchdog (monitors SEFS_ROOT)               │    ║
║  │                 Detects: create, modify, delete, move             │    ║
║  └────────────────────────┬─────────────────────────────────────────┘    ║
║                           │                                                ║
║                           ▼                                                ║
║  ┌───────────────────────────────────────────────────────────────────┐   ║
║  │                      PROCESSING PIPELINE                           │   ║
║  │                                                                    │   ║
║  │   ┌─────────────┐    ┌──────────────┐    ┌──────────────┐       │   ║
║  │   │ INTEGRITY   │───▶│  SEMANTIC    │───▶│ CLUSTERING   │       │   ║
║  │   │   AGENT     │    │    AGENT     │    │    AGENT     │       │   ║
║  │   │             │    │              │    │              │       │   ║
║  │   │  🛡️ Filter  │    │ 📝 Extract   │    │ 🔮 Group by  │       │   ║
║  │   │  system &   │    │  text from   │    │  semantic    │       │   ║
║  │   │  recently   │    │  PDF/TXT     │    │  similarity  │       │   ║
║  │   │  moved      │    │              │    │              │       │   ║
║  │   │  files      │    │ 🧬 Generate  │    │ 📊 UMAP 2D   │       │   ║
║  │   │             │    │  embeddings  │    │  projection  │       │   ║
║  │   └─────────────┘    └──────────────┘    └──────┬───────┘       │   ║
║  │                                                   │                │   ║
║  │                                                   ▼                │   ║
║  │                                          ┌──────────────┐         │   ║
║  │                                          │   FOLDER     │         │   ║
║  │                                          │    AGENT     │         │   ║
║  │                                          │              │         │   ║
║  │                                          │ 📁 Create    │         │   ║
║  │                                          │  semantic    │         │   ║
║  │                                          │  folders     │         │   ║
║  │                                          │              │         │   ║
║  │                                          │ 🚚 Move      │         │   ║
║  │                                          │  files into  │         │   ║
║  │                                          │  clusters    │         │   ║
║  │                                          └──────┬───────┘         │   ║
║  └─────────────────────────────────────────────────┼─────────────────┘   ║
║                                                     │                     ║
║                                                     ▼                     ║
║  ┌───────────────────────────────────────────────────────────────────┐   ║
║  │                         SERVICES LAYER                             │   ║
║  │                                                                    │   ║
║  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │   ║
║  │  │  Embedding   │  │   Vector     │  │     File     │           │   ║
║  │  │   Service    │  │    Store     │  │   Service    │           │   ║
║  │  │              │  │              │  │              │           │   ║
║  │  │ sentence-    │  │ In-memory    │  │ PyMuPDF for  │           │   ║
║  │  │ transformers │  │ embedding    │  │ PDF, plain   │           │   ║
║  │  │ all-MiniLM-  │  │ dictionary   │  │ reader for   │           │   ║
║  │  │ L6-v2        │  │ (thread-safe)│  │ TXT          │           │   ║
║  │  └──────────────┘  └──────────────┘  └──────────────┘           │   ║
║  │                                                                    │   ║
║  │  ┌──────────────┐                                                 │   ║
║  │  │ Projection   │                                                 │   ║
║  │  │   Service    │                                                 │   ║
║  │  │              │                                                 │   ║
║  │  │ UMAP for 2D  │                                                 │   ║
║  │  │ visualization│                                                 │   ║
║  │  └──────────────┘                                                 │   ║
║  └───────────────────────────────────────────────────────────────────┘   ║
║                                                                            ║
║                                  │                                         ║
║                                  ▼                                         ║
║  ┌───────────────────────────────────────────────────────────────────┐   ║
║  │                     WEBSOCKET MANAGER                              │   ║
║  │                 📡 Real-time state broadcast                       │   ║
║  │              ws://localhost:8000/ws                                │   ║
║  └─────────────────────────────┬─────────────────────────────────────┘   ║
║                                │                                           ║
╚════════════════════════════════│═══════════════════════════════════════════╝
                                 │
                                 │ WebSocket
                                 │ JSON messages
                                 │
                                 ▼
╔═══════════════════════════════════════════════════════════════════════════╗
║                   FRONTEND (React + TypeScript + Vite)                     ║
║                       http://localhost:5173                                ║
╠═══════════════════════════════════════════════════════════════════════════╣
║                                                                            ║
║  ┌───────────────────────────────────────────────────────────────────┐   ║
║  │                     WEBSOCKET CLIENT                               │   ║
║  │              sefsWebSocket.connect()                               │   ║
║  │         • Auto-reconnect on disconnect                             │   ║
║  │         • Ping/pong heartbeat                                      │   ║
║  └─────────────────────────────┬─────────────────────────────────────┘   ║
║                                │                                           ║
║                                ▼                                           ║
║  ┌───────────────────────────────────────────────────────────────────┐   ║
║  │                        APP COMPONENT                               │   ║
║  │                      State Management                              │   ║
║  │  • files: FileMetadata[]                                           │   ║
║  │  • clusters: ClusterInfo[]                                         │   ║
║  │  • connection status                                               │   ║
║  └─────────────────────────────┬─────────────────────────────────────┘   ║
║                                │                                           ║
║                                ▼                                           ║
║  ┌───────────────────────────────────────────────────────────────────┐   ║
║  │                   SEMANTIC GRAPH COMPONENT                         │   ║
║  │                      (React Flow)                                  │   ║
║  │                                                                    │   ║
║  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐           │   ║
║  │  │   FileNode   │  │  ClusterBg   │  │   Controls   │           │   ║
║  │  │              │  │              │  │              │           │   ║
║  │  │ • UMAP (x,y) │  │ • Background │  │ • Zoom       │           │   ║
║  │  │ • Metadata   │  │   regions    │  │ • Pan        │           │   ║
║  │  │ • Tooltip    │  │ • Labels     │  │ • Minimap    │           │   ║
║  │  │ • Click →    │  │ • Color by   │  │              │           │   ║
║  │  │   open file  │  │   cluster    │  │              │           │   ║
║  │  └──────────────┘  └──────────────┘  └──────────────┘           │   ║
║  │                                                                    │   ║
║  │         Nodes positioned by UMAP 2D projection                    │   ║
║  │         Colored by cluster label                                  │   ║
║  │         Animated edges between same-cluster files                 │   ║
║  └───────────────────────────────────────────────────────────────────┘   ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝


═══════════════════════════════════════════════════════════════════════════
                             DATA FLOW SUMMARY
═══════════════════════════════════════════════════════════════════════════

1. 📂 USER drops file → SEFS_ROOT/
2. 👁️ WATCHER detects file system event
3. 🛡️ INTEGRITY AGENT filters out self-triggered events
4. 📝 SEMANTIC AGENT extracts text
5. 🧬 SEMANTIC AGENT generates embedding (sentence-transformers)
6. 💾 VECTOR STORE saves embedding in memory
7. 🔮 CLUSTERING AGENT recalculates clusters (Agglomerative)
8. 📊 CLUSTERING AGENT generates 2D projection (UMAP)
9. 📁 FOLDER AGENT creates semantic folder
10. 🚚 FOLDER AGENT moves file to cluster folder
11. 📡 WEBSOCKET MANAGER broadcasts state update
12. 🌐 FRONTEND receives update via WebSocket
13. 📊 SEMANTIC GRAPH re-renders with new node

═══════════════════════════════════════════════════════════════════════════
                          TECHNOLOGY STACK
═══════════════════════════════════════════════════════════════════════════

BACKEND:
  • FastAPI - Web framework with async support
  • Watchdog - File system monitoring
  • sentence-transformers - Semantic embeddings (all-MiniLM-L6-v2)
  • scikit-learn - Agglomerative Clustering
  • UMAP - Dimensionality reduction for visualization
  • PyMuPDF - PDF text extraction
  • WebSockets - Real-time communication

FRONTEND:
  • React 18 - UI framework
  • TypeScript - Type safety
  • Vite - Build tool & dev server
  • React Flow (@xyflow/react) - Graph visualization
  • WebSocket API - Backend connection

═══════════════════════════════════════════════════════════════════════════
```
