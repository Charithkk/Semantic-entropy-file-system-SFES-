"""
SEFS - Semantic Entropy File System
Main entry point. Wires all agents, services, and the FastAPI server together.

Run with: python main.py
"""

import os
import sys
import asyncio
import time
from pathlib import Path
from datetime import datetime
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Ensure backend is on sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config
from websocket_manager import WebSocketManager
from watcher import FileWatcher

from services.embedding_service import EmbeddingService
from services.vector_store import VectorStore
from services.file_service import FileService
from services.conflict_service import ConflictService

from agents.semantic_agent import SemanticAgent
from agents.clustering_agent import ClusteringAgent
from agents.folder_agent import FolderAgent
from agents.integrity_agent import IntegrityAgent
from agents.drift_agent import DriftAgent

from models.file_metadata import FileMetadata, SEFSState


# ============================================
# Initialize Services
# ============================================
embedding_service = EmbeddingService()
vector_store = VectorStore()
conflict_service = ConflictService()

# ============================================
# Initialize Agents
# ============================================
semantic_agent = SemanticAgent(embedding_service, vector_store)
clustering_agent = ClusteringAgent(vector_store)
folder_agent = FolderAgent(conflict_service)
integrity_agent = IntegrityAgent()
drift_agent = DriftAgent(embedding_service, vector_store)

# ============================================
# WebSocket Manager
# ============================================
ws_manager = WebSocketManager()

# ============================================
# Processing lock to prevent concurrent pipeline runs
# ============================================
_processing_lock = asyncio.Lock()

# Track which files have been organized (so we can auto-reorganize on content changes)
_organized_files = set()


async def process_file_event(file_path: str, event_type: str, extra: dict):
    """
    Main pipeline triggered by file system events.
    
    Flow:
        1. IntegrityAgent check
        2. SemanticAgent: extract text + embed
        3. ClusteringAgent: recluster all
        4. FolderAgent: organize folders
        5. Broadcast state via WebSocket
    """
    async with _processing_lock:
        try:
            print(f"\n{'='*60}")
            print(f"[PIPELINE] Event: {event_type} → {Path(file_path).name}")
            print(f"{'='*60}")
            
            # Notify frontend of activity
            await ws_manager.send_notification(f"Processing event: {event_type} on {Path(file_path).name}", "info")

            if event_type == "deleted":
                semantic_agent.remove_file(file_path)
                print(f"[PIPELINE] File removed from vector store")

            elif event_type == "moved":
                dest_path = extra.get("dest_path", "")
                if dest_path:
                    # Semantic Agent update
                    semantic_agent.update_file_path(file_path, dest_path)
                    # Integrity check
                    integrity_agent.mark_as_moved(file_path, dest_path)
                    print(f"[PIPELINE] File path updated in vector store")

            elif event_type in ("created", "modified"):
                # Check if file exists
                if not os.path.exists(file_path):
                    print(f"[PIPELINE] File no longer exists: {file_path}")
                    return

                # Check stability (file still writing?)
                if not integrity_agent.is_file_stable(file_path):
                    print(f"[PIPELINE] File not stable yet (writing...), skipping: {file_path}")
                    return

                # Check for semantic drift (only for modifications)
                has_drifted = False
                if event_type == "modified":
                    has_drifted = drift_agent.check_drift(file_path)
                    if has_drifted:
                        print(f"[PIPELINE] ⚠️  Semantic drift detected!")
                        await ws_manager.send_notification(
                            f"Content changed: {Path(file_path).name} - recalculating...", 
                            "info"
                        )

                # Step 2: Semantic Analysis (Extract Text + Embed)
                print(f"[PIPELINE] Extracting semantics...")
                success = semantic_agent.process_file(file_path)
                if not success:
                    print(f"[PIPELINE] SemanticAgent failed or skipped: {file_path}")
                    return

            # Step 3: Recluster (Core Loop)
            # Always recluster if we have enough files to potentially change structure
            if vector_store.count >= 1:
                print(f"[PIPELINE] Recalculating clusters...")
                await ws_manager.send_notification("Recalculating semantic clusters...", "info")
                
                labels = clustering_agent.recluster()

                # Step 4: Auto-reorganization for modified files with semantic drift
                # If this file was previously organized AND has drifted, move it automatically
                if event_type == "modified" and has_drifted and file_path in _organized_files:
                    if vector_store.count >= Config.MIN_CLUSTER_SIZE:
                        print(f"[PIPELINE] 🔄 Auto-reorganizing drifted file...")
                        
                        cluster_names = {
                            label: clustering_agent.get_cluster_name(label)
                            for label in set(labels.values())
                        }
                        
                        # Organize just this one file
                        moved = folder_agent.organize_files(
                            {file_path: labels.get(file_path, -1)}, 
                            cluster_names
                        )
                        
                        if moved:
                            new_path = list(moved.values())[0]
                            semantic_agent.update_file_path(file_path, new_path)
                            integrity_agent.mark_as_moved(file_path, new_path)
                            _organized_files.discard(file_path)
                            _organized_files.add(new_path)
                            
                            folder_agent.clear_move_flags()
                            
                            new_folder = os.path.basename(os.path.dirname(new_path))
                            await ws_manager.send_notification(
                                f"📁 Moved {Path(file_path).name} → {new_folder} (content changed)",
                                "success"
                            )
                else:
                    # New files or non-drifted files: wait for manual organization
                    print(f"[PIPELINE] Clusters calculated. Ready to organize on demand.")

            # Step 5: Broadcast state
            print(f"[PIPELINE] Broadcasting state update...")
            state = build_state()
            await ws_manager.send_state_update(state)
            await ws_manager.send_notification("System update complete (Ready to Organize)", "success")

            print(f"[PIPELINE] ✅ Complete. Tracked files: {vector_store.count}")

        except Exception as e:
            print(f"[PIPELINE] ❌ Error: {e}")
            import traceback
            traceback.print_exc()
            await ws_manager.send_notification(f"Error processing file: {str(e)}", "error")


def build_state() -> dict:
    """Build the complete SEFS state for WebSocket broadcast."""
    paths, embeddings = vector_store.get_all_embeddings()
    
    files = []
    for path in paths:
        label = clustering_agent.get_label(path)
        cluster_name = clustering_agent.get_cluster_name(label)
        x, y = clustering_agent.get_coords(path)
        x3d, y3d, z3d = clustering_agent.get_coords_3d(path)
        text = vector_store.get_text(path)
        
        # Get conflict resolution info
        is_pinned = conflict_service.is_pinned(path)
        pinned_folder = conflict_service.get_pinned_folder(path) or ""
        bookmarks = conflict_service.get_bookmarks_for_file(path)
        
        file_meta = FileMetadata(
            file_name=os.path.basename(path),
            file_path=path,
            original_path=path,
            current_folder=os.path.basename(os.path.dirname(path)),
            cluster_label=label,
            cluster_name=cluster_name,
            x=x,
            y=y,
            z=z3d,
            extension=Path(path).suffix,
            size_bytes=FileService.get_file_size(path),
            text_preview=text[:200] if text else "",
            is_pinned=is_pinned,
            pinned_folder=os.path.basename(pinned_folder) if pinned_folder else "",
            bookmarks=bookmarks
        )
        files.append(file_meta.model_dump())

    clusters = clustering_agent.get_cluster_info()

    state = SEFSState(
        files=files,
        clusters=clusters,
        total_files=len(files),
        total_clusters=len(clusters),
        timestamp=datetime.now().isoformat()
    )
    return state.model_dump()


def scan_existing_files():
    """Scan SEFS_ROOT for existing files and process them."""
    root = Config.SEFS_ROOT
    print(f"\n[STARTUP] Scanning existing files in {root}...")
    
    count = 0
    for dirpath, dirnames, filenames in os.walk(root):
        for filename in filenames:
            file_path = os.path.join(dirpath, filename)
            if FileService.is_supported(file_path):
                semantic_agent.process_file(file_path)
                count += 1
    
    if count > 0:
        print(f"[STARTUP] Processed {count} existing files")
        clustering_agent.recluster()
        # Auto-organize DISABLED on startup
    else:
        print("[STARTUP] No existing files found")


# ============================================
# FastAPI Application
# ============================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown."""
    # Startup
    Config.summary()
    Config.ensure_sefs_root()
    
    # Scan existing files
    scan_existing_files()
    
    # Start file watcher
    loop = asyncio.get_event_loop()
    watcher = FileWatcher(process_file_event, integrity_agent, folder_agent)
    watcher.start(loop)
    
    print("\n" + "=" * 60)
    print("  🧠 SEFS Backend is RUNNING")
    print(f"  📂 Watching: {Config.SEFS_ROOT}")
    print(f"  🌐 WebSocket: ws://localhost:{Config.BACKEND_PORT}{Config.WS_PATH}")
    print(f"  📡 API: http://localhost:{Config.BACKEND_PORT}")
    print("=" * 60 + "\n")
    
    yield
    
    # Shutdown
    watcher.stop()
    print("[SEFS] Shutting down...")


app = FastAPI(
    title="SEFS - Semantic Entropy File System",
    description="AI-powered file organization using semantic embeddings",
    version="1.0.0",
    lifespan=lifespan
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# REST Endpoints
# ============================================

@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "service": "SEFS",
        "status": "running",
        "files_tracked": vector_store.count,
        "sefs_root": Config.SEFS_ROOT
    }


@app.get("/api/state")
async def get_state():
    """Get current SEFS state (files, clusters, projections)."""
    return build_state()


@app.post("/api/organize")
async def organize_files_endpoint():
    """Manually trigger file organization based on current clusters."""
    try:
        if vector_store.count < Config.MIN_CLUSTER_SIZE:
             await ws_manager.send_notification("Not enough files to organize.", "warning")
             return {"status": "skipped", "message": "Not enough files"}

        await ws_manager.send_notification("Starting Manual Organization...", "info")
        
        # 1. Re-ensure clustering is fresh
        labels = clustering_agent.recluster()
        
        # 2. Prepare names
        cluster_names = {
            label: clustering_agent.get_cluster_name(label)
            for label in set(labels.values())
        }
        
        # 3. MOVE FILES
        moved = folder_agent.organize_files(labels, cluster_names)
        
        # 4. Update paths and track organized files
        count = 0
        for old_path, new_path in moved.items():
            semantic_agent.update_file_path(old_path, new_path)
            integrity_agent.mark_as_moved(old_path, new_path)
            _organized_files.add(new_path)  # Mark as organized for future drift tracking
            count += 1
            
            # Notify frontend of specific moves
            fname = os.path.basename(old_path)
            new_folder = os.path.basename(os.path.dirname(new_path))
            await ws_manager.send_notification(f"Moved {fname} -> 📂 {new_folder}", "success")

        folder_agent.clear_move_flags()
        
        # 5. Broadcast final state
        state = build_state()
        await ws_manager.send_state_update(state)
        await ws_manager.send_notification(f"Organization Complete! Moved {count} files.", "success")
        
        return {"status": "success", "moved_count": count}
        
    except Exception as e:
        print(f"Organization failed: {e}")
        import traceback
        traceback.print_exc()
        await ws_manager.send_notification(f"Organization Failed: {e}", "error")
        return {"status": "error", "message": str(e)}


@app.get("/api/files")
async def get_files():
    """Get all tracked files."""
    state = build_state()
    return {"files": state["files"], "total": state["total_files"]}


@app.get("/api/clusters")
async def get_clusters():
    """Get cluster information."""
    return {"clusters": clustering_agent.get_cluster_info()}


@app.get("/api/preview")
async def preview_file(path: str):
    """Serve file for inline preview in the browser."""
    # Ensure path is normalized
    full_path = os.path.abspath(os.path.join(Config.SEFS_ROOT, path.lstrip('/\\')))
    
    if not os.path.exists(full_path) or not os.path.isfile(full_path):
        return {"error": "File not found"}

    # Security check: Ensure file is within SEFS_ROOT
    if not full_path.startswith(os.path.abspath(Config.SEFS_ROOT)):
        return {"error": "Access denied"}

    from fastapi.responses import FileResponse
    return FileResponse(
        full_path, 
        content_disposition_type="inline"
    )

@app.post("/api/rescan")
async def rescan():
    """Trigger a full rescan of SEFS_ROOT."""
    vector_store.clear()
    scan_existing_files()
    state = build_state()
    await ws_manager.send_state_update(state)
    return {"status": "rescan complete", "files": vector_store.count}


# ============================================
# Conflict Resolution Endpoints
# ============================================

@app.post("/api/pin-file")
async def pin_file(request: Request):
    """Pin a file to its current folder."""
    data = await request.json()
    file_path = data.get("file_path")
    folder = data.get("folder", os.path.dirname(file_path))
    
    if not file_path:
        return {"success": False, "error": "No file_path provided"}
    
    success = conflict_service.pin_file(file_path, folder)
    
    if success:
        state = build_state()
        await ws_manager.send_state_update(state)
        await ws_manager.send_notification(f"📌 Pinned {os.path.basename(file_path)}", "success")
    
    return {"success": success}


@app.post("/api/unpin-file")
async def unpin_file(request: Request):
    """Unpin a file, allowing automatic moves."""
    data = await request.json()
    file_path = data.get("file_path")
    
    if not file_path:
        return {"success": False, "error": "No file_path provided"}
    
    success = conflict_service.unpin_file(file_path)
    
    if success:
        state = build_state()
        await ws_manager.send_state_update(state)
        await ws_manager.send_notification(f"🔓 Unpinned {os.path.basename(file_path)}", "success")
    
    return {"success": success}


@app.post("/api/create-bookmark")
async def create_bookmark(request: Request):
    """Create a semantic bookmark."""
    data = await request.json()
    name = data.get("name")
    files = data.get("files", [])
    description = data.get("description", "")
    color = data.get("color", "#3b82f6")
    
    if not name:
        return {"success": False, "error": "Bookmark name required"}
    
    success = conflict_service.create_bookmark(name, files, description, color)
    
    if success:
        state = build_state()
        await ws_manager.send_state_update(state)
        await ws_manager.send_notification(f"🔖 Created bookmark: {name}", "success")
    
    return {"success": success}


@app.post("/api/add-to-bookmark")
async def add_to_bookmark(request: Request):
    """Add a file to an existing bookmark."""
    data = await request.json()
    bookmark_name = data.get("bookmark_name")
    file_path = data.get("file_path")
    
    if not bookmark_name or not file_path:
        return {"success": False, "error": "bookmark_name and file_path required"}
    
    success = conflict_service.add_to_bookmark(bookmark_name, file_path)
    
    if success:
        state = build_state()
        await ws_manager.send_state_update(state)
    
    return {"success": success}


@app.post("/api/remove-from-bookmark")
async def remove_from_bookmark(request: Request):
    """Remove a file from a bookmark."""
    data = await request.json()
    bookmark_name = data.get("bookmark_name")
    file_path = data.get("file_path")
    
    if not bookmark_name or not file_path:
        return {"success": False, "error": "bookmark_name and file_path required"}
    
    success = conflict_service.remove_from_bookmark(bookmark_name, file_path)
    
    if success:
        state = build_state()
        await ws_manager.send_state_update(state)
    
    return {"success": success}


@app.get("/api/bookmarks")
async def get_bookmarks():
    """Get all semantic bookmarks."""
    return {"bookmarks": conflict_service.get_all_bookmarks()}


@app.post("/api/record-manual-move")
async def record_manual_move(request: Request):
    """Record a manual file move as an override."""
    data = await request.json()
    file_path = data.get("file_path")
    from_folder = data.get("from_folder")
    to_folder = data.get("to_folder")
    
    if not all([file_path, from_folder, to_folder]):
        return {"success": False, "error": "file_path, from_folder, and to_folder required"}
    
    conflict_service.record_manual_move(file_path, from_folder, to_folder)
    
    return {"success": True}


@app.post("/api/move-file")
async def move_file_physical(request: Request):
    """Move a file to a different folder in the OS filesystem."""
    data = await request.json()
    file_path = data.get("file_path")
    target_folder = data.get("target_folder")
    
    if not file_path or not target_folder:
        return {"success": False, "error": "file_path and target_folder required"}
    
    try:
        if not os.path.exists(file_path):
            return {"success": False, "error": f"File not found: {file_path}"}
        
        # Ensure target folder is within SEFS_ROOT
        root = Config.SEFS_ROOT
        target_full_path = os.path.join(root, target_folder)
        
        if not target_full_path.startswith(root):
            return {"success": False, "error": "Target folder must be within SEFS_ROOT"}
        
        # Create target folder if it doesn't exist
        os.makedirs(target_full_path, exist_ok=True)
        
        # Get filename and construct new path
        filename = os.path.basename(file_path)
        new_path = os.path.join(target_full_path, filename)
        
        # Handle name collision
        if os.path.exists(new_path):
            stem = Path(filename).stem
            ext = Path(filename).suffix
            counter = 1
            while os.path.exists(new_path):
                new_path = os.path.join(target_full_path, f"{stem}_{counter}{ext}")
                counter += 1
        
        # Move the file
        import shutil
        shutil.move(file_path, new_path)
        
        # Record as manual move
        from_folder = os.path.basename(os.path.dirname(file_path))
        conflict_service.record_manual_move(file_path, from_folder, target_folder)
        
        await ws_manager.send_notification(f"✅ Moved {filename} to {target_folder}", "success")
        
        return {"success": True, "new_path": new_path}
        
    except Exception as e:
        print(f"[API] Error moving file: {e}")
        import traceback
        traceback.print_exc()
        return {"success": False, "error": str(e)}


# ============================================
# WebSocket Endpoint
# ============================================

@app.websocket(Config.WS_PATH)
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time SEFS state updates."""
    await ws_manager.connect(websocket)
    
    # Send initial state
    try:
        state = build_state()
        await ws_manager.send_state_update(state)
    except Exception as e:
        print(f"[WS] Error sending initial state: {e}")
    
    try:
        while True:
            # Keep connection alive, listen for any client messages
            data = await websocket.receive_text()
            
            # Handle client requests
            if data == "ping":
                await websocket.send_text('{"type": "pong"}')
            elif data == "rescan":
                vector_store.clear()
                scan_existing_files()
                state = build_state()
                await ws_manager.send_state_update(state)
                
    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket)
    except Exception as e:
        print(f"[WS] Connection error: {e}")
        await ws_manager.disconnect(websocket)

# Serve files as static content
app.mount("/files", StaticFiles(directory=Config.SEFS_ROOT), name="files")


# ============================================
# Entry Point
# ============================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=Config.BACKEND_HOST,
        port=Config.BACKEND_PORT,
        reload=False,
        log_level="info"
    )
