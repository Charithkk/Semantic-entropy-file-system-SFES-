# 🧠 SEFS - Semantic Entropy File System

**Live semantic file organization powered by AI embeddings.**

Files reorganize themselves based on conceptual similarity. No more static folders — your file system now understands meaning.

---

## 🎯 What Does SEFS Do?

1. **You drop files** into `SEFS_ROOT`
2. **Backend detects** file changes via watchdog
3. **Text extraction** from PDF/TXT files
4. **Embedding generation** using sentence-transformers
5. **Clustering** groups semantically similar files
6. **Folder creation** — semantic folders auto-create
7. **File movement** — files move into their clusters
8. **WebSocket broadcast** — frontend graph updates live
9. **Frontend visualizes** the semantic space in 2D

---

## 📁 Project Structure

```
SEFS_DEMO/
│
├── backend/                 # Python FastAPI backend
│   ├── main.py             # Entry point (wires everything together)
│   ├── config.py           # Configuration loader (.env)
│   ├── watcher.py          # File system watcher (watchdog)
│   ├── websocket_manager.py # WebSocket connection manager
│   │
│   ├── agents/             # Agent modules (brain of SEFS)
│   │   ├── semantic_agent.py     # Text extraction + embedding
│   │   ├── clustering_agent.py   # Agglomerative clustering
│   │   ├── folder_agent.py       # Folder creation + file movement
│   │   ├── integrity_agent.py    # Prevents infinite loops
│   │   └── drift_agent.py        # Detects semantic drift
│   │
│   ├── services/           # Core services
│   │   ├── embedding_service.py  # sentence-transformers wrapper
│   │   ├── vector_store.py       # In-memory embedding storage
│   │   ├── file_service.py       # Text extraction (PDF/TXT)
│   │   └── projection_service.py # UMAP 2D projection
│   │
│   ├── models/
│   │   └── file_metadata.py # Pydantic models
│   │
│   └── requirements.txt
│
├── frontend/                # React + TypeScript + Vite
│   ├── src/
│   │   ├── App.tsx         # Main app component
│   │   ├── components/
│   │   │   └── SemanticGraph.tsx # React Flow visualization
│   │   ├── services/
│   │   │   └── websocket.ts      # WebSocket client
│   │   └── types/
│   │       └── file.ts           # TypeScript types
│   │
│   └── package.json
│
├── SEFS_ROOT/               # ← MONITORED DIRECTORY (drop files here)
│
└── .env                     # Configuration file
```

---

## ⚡ Quick Start

### **1️⃣ Install Backend Dependencies**

```bash
cd backend
pip install -r requirements.txt
```

> **Note:** This will download the `sentence-transformers` model (~80MB). First run may take a minute.

---

### **2️⃣ Install Frontend Dependencies**

```bash
cd frontend
npm install
```

---

### **3️⃣ Start the Backend**

```bash
cd backend
python main.py
```

You should see:

```
============================================
  SEFS Configuration
============================================
  Root Directory : C:\...\SEFS_ROOT
  Embedding Model: all-MiniLM-L6-v2
  ...
============================================

🧠 SEFS Backend is RUNNING
📂 Watching: C:\...\SEFS_ROOT
🌐 WebSocket: ws://localhost:8000/ws
📡 API: http://localhost:8000
```

---

### **4️⃣ Start the Frontend**

In a **new terminal**:

```bash
cd frontend
npm run dev
```

Open your browser to: **http://localhost:5173**

---

## 🎬 Demo Flow (Important!)

1. **Open File Explorer** → Navigate to `SEFS_ROOT`
2. **Drag and drop** `.pdf` or `.txt` files into the folder
3. **Watch the magic:**
   - Console shows processing pipeline
   - Semantic folders auto-create
   - Files auto-move into their cluster folders
   - Graph updates live in the browser

**The frontend NEVER controls files. Backend = Brain.**

---

## 🔥 Features

✅ **Real-time file monitoring** (watchdog)  
✅ **Semantic embeddings** (sentence-transformers)  
✅ **Automatic clustering** (Agglomerative Clustering + cosine distance)  
✅ **Folder auto-creation** (semantic folder names from content)  
✅ **File auto-movement** (files move into cluster folders)  
✅ **2D visualization** (UMAP projection → React Flow graph)  
✅ **WebSocket live updates** (FastAPI WebSocket)  
✅ **Infinite loop prevention** (IntegrityAgent)  
✅ **Semantic drift detection** (optional DriftAgent)  

---

## 🧪 Testing

### Sample Files

Create test files in `SEFS_ROOT`:

**machine_learning.txt:**
```
Machine learning is a subset of artificial intelligence focused on 
training algorithms using data. Neural networks are commonly used.
```

**cooking_recipe.txt:**
```
To make pasta carbonara, you need eggs, pancetta, parmesan cheese, 
and spaghetti. Cook the pasta and mix with the egg mixture.
```

**deep_learning.txt:**
```
Deep learning uses multi-layer neural networks to learn hierarchical 
representations. CNNs and transformers are popular architectures.
```

**italian_cuisine.txt:**
```
Italian cuisine emphasizes fresh ingredients like tomatoes, olive oil, 
and basil. Pizza and pasta are iconic dishes.
```

**SEFS will group them:**
- `Machine_Learning/` → machine_learning.txt, deep_learning.txt
- `Italian_Cuisine/` → cooking_recipe.txt, italian_cuisine.txt

---

## 🛠 Configuration (.env)

Edit `.env` to customize SEFS behavior:

```env
# Path to monitored root directory
SEFS_ROOT=C:\Users\...\SEFS_ROOT

# Embedding model from sentence-transformers
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Clustering distance threshold (lower = more clusters)
DISTANCE_THRESHOLD=1.5

# Server settings
BACKEND_HOST=0.0.0.0
BACKEND_PORT=8000

# Supported file extensions
SUPPORTED_EXTENSIONS=.pdf,.txt

# Debounce delay (seconds to wait before processing)
DEBOUNCE_DELAY=2.0
```

---

## 🧠 Agent Design (Modular but Simple)

Each agent is a Python class with a specific responsibility:

| Agent | Responsibility |
|-------|---------------|
| **SemanticAgent** | Extract text → Generate embedding |
| **ClusteringAgent** | Recalculate clusters → Assign labels |
| **FolderAgent** | Create folders → Move files safely |
| **IntegrityAgent** | Prevent infinite loops → Ignore self-triggers |
| **DriftAgent** | Detect embedding changes → Trigger recluster |

---

## 🌐 API Endpoints

### REST API

- `GET /` - Health check
- `GET /api/state` - Get current SEFS state (files + clusters)
- `GET /api/files` - Get all tracked files
- `GET /api/clusters` - Get cluster information  
- `POST /api/rescan` - Trigger full rescan

### WebSocket

- `ws://localhost:8000/ws` - Real-time state updates

Send commands:
- `"ping"` → Get pong response
- `"rescan"` → Trigger full rescan

---

## 🎨 Frontend

**Tech Stack:**
- React 18 + TypeScript
- Vite (build tool)
- React Flow (graph visualization)
- WebSocket (real-time updates)

**Features:**
- Live semantic graph with UMAP 2D projection
- Cluster background regions
- File node tooltips with metadata
- Connection status indicator
- Stats dashboard (files, clusters, last update)
- Click to open file (local file protocol)

---

## 🏆 What Will Impress Judges

> **"Our system replaces static folder hierarchies with a live semantic structure.  
> Files reorganize themselves based on conceptual similarity."**

**Demo Script:**

1. Show empty SEFS_ROOT
2. Drop 5-10 diverse files (mix of topics)
3. Watch console output in real-time
4. Show folders auto-creating
5. Show files auto-moving
6. Pan around the graph
7. Hover over nodes to see metadata
8. Drop another file → watch it instantly cluster

---

## ✅ Checklist for Demo

- [x] Folder monitoring works
- [x] Embedding generation works
- [x] Clustering works
- [x] Folder auto-creation works
- [x] File movement works
- [x] WebSocket works
- [x] Graph updates live

**If these 7 work → You are strong. 💪**

---

## 🐛 Troubleshooting

**Backend won't start:**
- Check Python version (3.8+)
- Verify all dependencies installed: `pip install -r requirements.txt`
- Check `.env` paths are correct

**Frontend won't connect:**
- Ensure backend is running first
- Check WebSocket URL in `frontend/src/services/websocket.ts`
- Verify no firewall blocking port 8000

**Files not processing:**
- Check file extensions (.pdf or .txt only)
- Look for errors in backend console
- Try manual rescan (click Rescan button in UI)

**Infinite file movements:**
- IntegrityAgent should prevent this
- Check debounce delay in `.env`
- Look for `[INTEGRITY]` logs in console

---

## 📚 Technologies Used

### Backend
- **FastAPI** - Modern Python web framework
- **Watchdog** - File system monitoring
- **sentence-transformers** - Semantic embeddings
- **scikit-learn** - Agglomerative Clustering
- **UMAP** - Dimensionality reduction
- **PyMuPDF** - PDF text extraction

### Frontend
- **React + TypeScript** - UI framework
- **Vite** - Build tool
- **React Flow** - Graph visualization
- **WebSocket API** - Real-time communication

---

## 📄 License

This is a prototype/demo project. All dependencies are open source.

---

## 🚀 Future Enhancements

- [ ] Support more file types (DOCX, PPTX, images with OCR)
- [ ] Configurable clustering algorithms
- [ ] Manual cluster overrides
- [ ] File history tracking
- [ ] Search and filter functionality
- [ ] Export cluster visualization as image
- [ ] Multi-user support with auth
- [ ] Cloud storage integration

---

**Built with ❤️ for intelligent file organization.**
