# ⚡ SEFS Quick Start Guide

## 🚀 Option 1: Automatic Start (Recommended)

Simply double-click `start.ps1` or run:

```powershell
.\start.ps1
```

This will:
- ✅ Check for backend dependencies (install if missing)
- ✅ Check for frontend dependencies (install if missing)
- ✅ Start backend in a new window
- ✅ Start frontend in a new window
- ✅ Open your browser automatically

---

## 🛠️ Option 2: Manual Start

### Step 1: Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Step 2: Install Frontend Dependencies

```bash
cd frontend
npm install
```

### Step 3: Start Backend

```bash
cd backend
python main.py
```

**Expected output:**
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
```

### Step 4: Start Frontend (New Terminal)

```bash
cd frontend
npm run dev
```

**Expected output:**
```
  VITE v7.3.1  ready in XXXms

  ➜  Local:   http://localhost:5173/
```

Open **http://localhost:5173** in your browser.

---

## 🎬 Demo the System

### 1️⃣ **Initial State**

- Backend console shows "Scanning existing files..."
- Frontend shows 6 files already processed
- Files are already clustered:
  - **AI/ML cluster** (3 files)
  - **Cuisine cluster** (2 files)  
  - **Energy cluster** (1 file)

### 2️⃣ **Add a New File**

**Option A: Create a new TXT file**

In `SEFS_ROOT`, create `quantum_computing.txt`:

```
Quantum computing uses quantum mechanical phenomena like superposition and 
entanglement to perform computations. Qubits can exist in multiple states 
simultaneously, enabling parallel processing. Quantum algorithms like Shor's 
and Grover's demonstrate exponential speedup for certain problems.
```

**Option B: Drop an existing file**

Drag any `.txt` or `.pdf` file into `SEFS_ROOT`.

### 3️⃣ **Watch the Magic ✨**

**Backend console:**
```
============================================================
[PIPELINE] Event: created → quantum_computing.txt
============================================================
[FILE_SERVICE] Extracted 234 chars from TXT: quantum_computing.txt
[SEMANTIC_AGENT] Processed: ...\quantum_computing.txt
[CLUSTERING_AGENT] Created 4 clusters from 7 files
[FOLDER_AGENT] Created folder: Quantum_Computing
[FOLDER_AGENT] Moved: quantum_computing.txt → Quantum_Computing/
[PIPELINE] ✅ Complete. Files: 7
```

**File Explorer:**
- New folder `Quantum_Computing/` appears
- File moves into the folder automatically

**Browser:**
- New node appears on the graph
- Graph re-layouts
- Node shows cluster color and position

---

## 🎨 Interact with the Graph

- **Pan** - Click and drag background
- **Zoom** - Mouse wheel or pinch
- **Hover** - See file metadata tooltip
- **Click node** - Attempt to open file (file:// protocol)

**Minimap:**
- Shows overview in bottom-right
- Click to jump to area

**Controls:**
- Zoom buttons in bottom-left
- Lock/unlock interaction

---

## 🔄 Test Reclustering

1. **Edit** an existing file (change content significantly)
2. **Save** the file
3. **Watch** backend detect modification
4. **See** file potentially move to different cluster

---

## 🐛 Troubleshooting

### Backend won't start

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Fix:**
```bash
cd backend
pip install -r requirements.txt
```

### Frontend shows "Disconnected"

**Cause:** Backend not running or port blocked

**Fix:**
1. Verify backend is running: Check for `SEFS Backend is RUNNING` message
2. Check port: Backend should be on `localhost:8000`
3. Check firewall: Ensure port 8000 is not blocked

### Files not processing

**Check:**
1. File extension: Only `.pdf` and `.txt` supported
2. Backend console: Look for error messages
3. File permissions: Ensure files are readable

**Manual rescan:**
- Click **Rescan** button in the frontend
- Or: `POST http://localhost:8000/api/rescan`

### "Infinite loop" - Files keep moving

**Rare but possible:** If files repeatedly move between folders

**Fix:**
1. Check `DEBOUNCE_DELAY` in `.env` (increase to 3.0 or 4.0)
2. Check backend logs for `[INTEGRITY]` messages
3. Restart backend

---

## 📊 API Endpoints

Once backend is running, you can test:

### Health Check
```bash
curl http://localhost:8000/
```

### Get Current State
```bash
curl http://localhost:8000/api/state
```

### Get Files
```bash
curl http://localhost:8000/api/files
```

### Get Clusters
```bash
curl http://localhost:8000/api/clusters
```

### Trigger Rescan
```bash
curl -X POST http://localhost:8000/api/rescan
```

---

## 🎯 Demo Script for Judges

### Script (3 minutes total)

**[0:00-0:30] Introduction**
> "We built SEFS — a file system that understands meaning. Files organize themselves based on semantic similarity using AI embeddings."

**[0:30-0:45] Show Initial State**
- Open browser → Show graph
- Point out existing clusters
- Mention it auto-processed 6 sample files on startup

**[0:45-1:30] Add New File**
- Open File Explorer side-by-side
- Create `quantum_computing.txt` (or drop a PDF)
- Watch backend console in real-time

**[1:30-2:15] Show Organization**
- Folder appears in File Explorer
- File moves automatically
- Graph updates with new node
- Hover to show metadata tooltip

**[2:15-2:45] Add Another File (Different Topic)**
- Drop a file about a completely different topic
- Show it creates/joins different cluster
- Demonstrate semantic separation

**[2:45-3:00] Closing**
> "This is a new way to organize information — by meaning, not manual folders. The file system becomes intelligent."

---

## ✅ Pre-Demo Checklist

- [ ] Backend running without errors
- [ ] Frontend connected (shows "Connected")
- [ ] Sample files loaded and clustered
- [ ] Browser window visible to audience
- [ ] File Explorer window open to `SEFS_ROOT`
- [ ] Backend console visible (for technical audience)
- [ ] Test file ready to drop (e.g., `quantum_computing.txt`)

---

## 🎓 Key Points to Emphasize

1. **Real-time Processing** - "Watch the backend console — it detects the file in milliseconds"
2. **OS-Level Operations** - "These are real folders, real file movements, not simulation"
3. **Semantic Understanding** - "The AI reads the content and groups by meaning"
4. **Live Visualization** - "The graph updates immediately via WebSocket"
5. **Modular Architecture** - "Each agent has one job — semantic extraction, clustering, folder operations..."

---

## 🔥 Impact Statement

> **"Traditional file systems force YOU to organize files. SEFS organizes them for you — by understanding what they mean."**

---

That's it! You're ready to demo. 🚀

**Questions?** Check `README.md` for full documentation.
