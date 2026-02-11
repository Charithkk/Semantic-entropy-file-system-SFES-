/**
 * SEFS WebSocket Service
 * Manages WebSocket connection to the SEFS backend.
 * Auto-reconnects on disconnection.
 */

import type { SEFSState, WSMessage } from "../types/file";

const WS_URL = "ws://localhost:8000/ws";
const RECONNECT_DELAY = 3000;

type StateCallback = (state: SEFSState) => void;
type StatusCallback = (connected: boolean) => void;
type NotificationCallback = (message: string, level: string) => void;

class SEFSWebSocket {
    private ws: WebSocket | null = null;
    private onStateUpdate: StateCallback | null = null;
    private onConnectionChange: StatusCallback | null = null;
    private onNotification: NotificationCallback | null = null;
    private reconnectTimer: number | null = null;
    private _isConnected: boolean = false;

    /**
     * Connect to the SEFS backend WebSocket.
     */
    connect(
        onStateUpdate: StateCallback,
        onConnectionChange: StatusCallback,
        onNotification?: NotificationCallback
    ) {
        this.onStateUpdate = onStateUpdate;
        this.onConnectionChange = onConnectionChange;
        this.onNotification = onNotification || null;

        this._connect();
    }

    private _connect() {
        try {
            console.log("[WS] Connecting to", WS_URL);
            this.ws = new WebSocket(WS_URL);

            this.ws.onopen = () => {
                console.log("[WS] Connected");
                this._isConnected = true;
                this.onConnectionChange?.(true);

                // Clear any reconnect timer
                if (this.reconnectTimer) {
                    clearTimeout(this.reconnectTimer);
                    this.reconnectTimer = null;
                }
            };

            this.ws.onmessage = (event: MessageEvent) => {
                try {
                    const msg: WSMessage = JSON.parse(event.data);

                    switch (msg.type) {
                        case "state_update":
                            if (msg.data) {
                                this.onStateUpdate?.(msg.data);
                            }
                            break;

                        case "notification":
                            if (msg.message) {
                                this.onNotification?.(msg.message, msg.level || "info");
                            }
                            break;

                        case "pong":
                            // Heartbeat response
                            break;

                        default:
                            console.log("[WS] Unknown message type:", msg.type);
                    }
                } catch (err) {
                    console.error("[WS] Error parsing message:", err);
                }
            };

            this.ws.onclose = () => {
                console.log("[WS] Disconnected");
                this._isConnected = false;
                this.onConnectionChange?.(false);
                this._scheduleReconnect();
            };

            this.ws.onerror = (error) => {
                console.error("[WS] Error:", error);
            };
        } catch (err) {
            console.error("[WS] Connection failed:", err);
            this._scheduleReconnect();
        }
    }

    private _scheduleReconnect() {
        if (this.reconnectTimer) return;

        console.log(`[WS] Reconnecting in ${RECONNECT_DELAY / 1000}s...`);
        this.reconnectTimer = window.setTimeout(() => {
            this.reconnectTimer = null;
            this._connect();
        }, RECONNECT_DELAY);
    }

    /**
     * Send a message to the backend.
     */
    send(message: string) {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(message);
        }
    }

    /**
     * Request a full rescan from the backend.
     */
    requestRescan() {
        this.send("rescan");
    }

    /**
     * Send a ping to keep the connection alive.
     */
    ping() {
        this.send("ping");
    }

    /**
     * Disconnect from the WebSocket.
     */
    disconnect() {
        if (this.reconnectTimer) {
            clearTimeout(this.reconnectTimer);
            this.reconnectTimer = null;
        }
        if (this.ws) {
            this.ws.close();
            this.ws = null;
        }
        this._isConnected = false;
    }

    get isConnected(): boolean {
        return this._isConnected;
    }
}

// Singleton instance
export const sefsWebSocket = new SEFSWebSocket();
