"""
SEFS WebSocket Manager
Manages WebSocket connections and broadcasts SEFS state updates to all clients.
"""

import json
import asyncio
from typing import Set
from fastapi import WebSocket
from datetime import datetime


class WebSocketManager:
    """
    Manages active WebSocket connections and broadcasts state updates.
    
    All connected frontends receive real-time updates when:
        - Files are added/removed
        - Clusters are recalculated  
        - Files are moved to new folders
    """

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        print("[WEBSOCKET] Manager initialized")

    async def connect(self, websocket: WebSocket):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.add(websocket)
        print(f"[WEBSOCKET] Client connected. Total: {len(self.active_connections)}")

    async def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        self.active_connections.discard(websocket)
        print(f"[WEBSOCKET] Client disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, data: dict):
        """Send data to all connected WebSocket clients."""
        if not self.active_connections:
            return

        message = json.dumps(data, default=str)
        disconnected = set()

        for connection in self.active_connections.copy():
            try:
                await connection.send_text(message)
            except Exception as e:
                print(f"[WEBSOCKET] Error sending to client: {e}")
                disconnected.add(connection)

        # Clean up disconnected clients
        for conn in disconnected:
            self.active_connections.discard(conn)

    async def send_state_update(self, state: dict):
        """Broadcast a full state update to all clients."""
        payload = {
            "type": "state_update",
            "data": state,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast(payload)

    async def send_notification(self, message: str, level: str = "info"):
        """Send a notification message to all clients."""
        payload = {
            "type": "notification",
            "message": message,
            "level": level,
            "timestamp": datetime.now().isoformat()
        }
        await self.broadcast(payload)

    @property
    def client_count(self) -> int:
        """Number of active connections."""
        return len(self.active_connections)
