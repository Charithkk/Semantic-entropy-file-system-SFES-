/**
 * SEFS Professional Dashboard
 * Olive green theme with lucide-react icons
 */

import { useEffect, useState } from "react";
import { Toaster, toast } from "sonner";
import { RefreshCw, Activity, Folder, FileText, Clock, Play, ChevronLeft, ChevronRight } from "lucide-react";
import SemanticGraph from "./components/SemanticGraph";
import FolderTree from "./components/FolderTree";
import VisualizationSwitcher, { type VisualizationMode } from "./components/VisualizationSwitcher";
import ClusterLegend from './components/ClusterLegend';
import { sefsWebSocket } from "./services/websocket";
import type { SEFSState } from "./types/file";
import "./App.css";

function App() {
  const [state, setState] = useState<SEFSState>({
    files: [],
    clusters: [],
    total_files: 0,
    total_clusters: 0,
    timestamp: "",
  });

  const [pendingState, setPendingState] = useState<SEFSState | null>(null);
  const [showLiveUpdates, setShowLiveUpdates] = useState(true); // Default TRUE to show chaos
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const [isConnected, setIsConnected] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [visualizationMode, setVisualizationMode] = useState<VisualizationMode>('2D');

  useEffect(() => {
    sefsWebSocket.connect(
      (newState: SEFSState) => {
        console.log("[APP] State update received (Buffered):", newState);
        setPendingState(newState);

        if (showLiveUpdates) {
          setState(newState);
          setIsProcessing(false);
        }
      },
      (connected: boolean) => {
        console.log("[APP] Connection status:", connected);
        setIsConnected(connected);
        if (connected) toast.success("Connected to SEFS Backend");
        else toast.error("Disconnected from SEFS Backend");
      },
      (message: string, level: string) => {
        console.log("[APP] Notification:", message, level);

        if (message.toLowerCase().includes("processing") || message.toLowerCase().includes("recalculating")) {
          setIsProcessing(true);
          // Silent processing (only spinner)
        } else if (level === "success") {
          toast.success(message);
        } else if (level === "error") {
          toast.error(message);
        } else {
          toast.message(message);
        }
      }
    );

    const pingInterval = setInterval(() => {
      if (sefsWebSocket.isConnected) {
        sefsWebSocket.ping();
      }
    }, 30000);

    // Listen for rescan events from drag-drop operations
    const handleRescanEvent = () => {
      console.log('[APP] Rescan requested after file move');
      setIsProcessing(true);
      sefsWebSocket.requestRescan();
    };

    window.addEventListener('sefs-rescan', handleRescanEvent);

    return () => {
      clearInterval(pingInterval);
      window.removeEventListener('sefs-rescan', handleRescanEvent);
      sefsWebSocket.disconnect();
    };
  }, [showLiveUpdates]); // Dependency ensures callback uses latest flag

  const handleRescan = () => {
    setIsProcessing(true);
    sefsWebSocket.requestRescan();
  };

  const handleOrganize = async () => {
    setIsProcessing(true);
    try {
      // 1. Enable live updates to show the result
      setShowLiveUpdates(true);

      // 2. If we have pending state, show it immediately (optimistic update)
      if (pendingState) {
        setState(pendingState);
      }

      // 3. Trigger backend organization
      const response = await fetch("http://localhost:8000/api/organize", {
        method: "POST",
      });
      const data = await response.json();
      console.log("[APP] Organize result:", data);

      // The backend will send a final state update via WebSocket, which we will now accept.
    } catch (error) {
      console.error("[APP] Organize failed:", error);
      toast.error("Organization failed");
    } finally {
      // setIsProcessing(false) will be handled by websocket state update
    }
  };

  const formatTimestamp = (ts: string): string => {
    if (!ts) return "Never";
    try {
      return new Date(ts).toLocaleTimeString();
    } catch {
      return "Unknown";
    }
  };

  return (
    <div className="flex flex-col h-screen bg-olive-50">
      <Toaster position="top-right" richColors />
      {/* Header */}
      <header className="bg-white border-b border-olive-200 shadow-sm">
        <div className="px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setIsSidebarOpen(!isSidebarOpen)}
              className="p-2 hover:bg-olive-50 rounded-lg transition-colors text-primary-700"
              title={isSidebarOpen ? "Collapse Sidebar" : "Expand Sidebar"}
            >
              {isSidebarOpen ? <ChevronLeft className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
            </button>
            <div className="p-2 bg-primary-100 rounded-lg">
              <Folder className="w-6 h-6 text-primary-600" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-primary-900 leading-none">SEFS Dashboard</h1>
              <p className="text-xs text-primary-600 font-medium mt-1">Semantic Entropy File System</p>
            </div>
          </div>

          <div className="flex items-center gap-6">
            {/* Stats */}
            <div className="flex items-center gap-5 text-sm">
              <div className="flex items-center gap-2">
                <FileText className="w-4 h-4 text-primary-600" />
                <span className="text-neutral-600 font-medium">Files:</span>
                <span className="font-bold text-primary-700">{state.total_files}</span>
              </div>
              <div className="w-px h-5 bg-neutral-200"></div>
              <div className="flex items-center gap-2">
                <Folder className="w-4 h-4 text-accent-600" />
                <span className="text-neutral-600 font-medium">Clusters:</span>
                <span className="font-bold text-accent-700">{state.total_clusters}</span>
              </div>
              <div className="w-px h-5 bg-neutral-200"></div>
              <div className="flex items-center gap-2">
                <Clock className="w-4 h-4 text-neutral-500" />
                <span className="text-neutral-600 font-medium">Updated:</span>
                <span className="font-mono text-xs text-neutral-700 bg-neutral-100 px-2 py-0.5 rounded">
                  {formatTimestamp(state.timestamp)}
                </span>
              </div>
            </div>

            {/* Connection Status */}
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-md bg-olive-50 border border-olive-200">
              <div className={`status-dot ${isConnected ? 'connected' : 'disconnected'}`}></div>
              <span className={`text-xs font-semibold ${isConnected ? 'text-success-700' : 'text-error-700'}`}>
                {isConnected ? "Connected" : "Disconnected"}
              </span>
            </div>

            {/* Processing Indicator */}
            {isProcessing && (
              <div className="flex items-center gap-2 px-3 py-1.5 rounded-md bg-warning-50 border border-warning-200">
                <Activity className="w-4 h-4 text-warning-700 animate-spin" />
                <span className="text-xs font-semibold text-warning-700">Processing...</span>
              </div>
            )}

            {/* Organize Button */}
            <button
              onClick={handleOrganize}
              disabled={!isConnected || isProcessing}
              className={`btn inline-flex items-center gap-2 ${isConnected ? 'bg-accent-600 hover:bg-accent-700 text-white shadow-md' : 'opacity-50 cursor-not-allowed'
                } px-4 py-2 rounded-lg font-semibold transition-all`}
            >
              <Play className="w-4 h-4 fill-white" />
              Organize Files
            </button>

            {/* Rescan Button */}
            <button
              onClick={handleRescan}
              disabled={!isConnected}
              className={`btn inline-flex items-center gap-2 ${isConnected ? 'btn-primary' : 'btn-secondary opacity-50 cursor-not-allowed'
                }`}
            >
              <RefreshCw className="w-4 h-4" />
              Rescan
            </button>
          </div>
        </div>
      </header>

      {/* Main Content: Two-Panel Layout */}
      <main className="flex-1 flex overflow-hidden">
        {isConnected ? (
          <>
            {/* Left Panel: Folder Tree Sidebar (Collapsible) */}
            <aside
              className={`transition-all duration-300 ease-in-out flex-shrink-0 shadow-md overflow-hidden bg-white border-r border-olive-200 ${
                isSidebarOpen ? 'w-[280px] opacity-100' : 'w-0 opacity-0 border-none'
              }`}
            >
              <div className="w-[280px] h-full">
                <FolderTree files={state.files} />
              </div>
            </aside>

            {/* Right Panel: Graph Visualization */}
            <div className="flex-1 bg-olive-50 relative">
              {state.total_files > 0 ? (
                <>
                  <SemanticGraph files={state.files} clusters={state.clusters} mode={visualizationMode} />
                  <VisualizationSwitcher mode={visualizationMode} onModeChange={setVisualizationMode} />
                  <ClusterLegend clusters={state.clusters} />
                </>
              ) : (
                <div className="h-full flex flex-col items-center justify-center p-8">
                  <div className="max-w-lg text-center">
                    <div className="mb-6 bg-primary-100 w-20 h-20 rounded-2xl flex items-center justify-center mx-auto">
                      <Folder className="w-10 h-10 text-primary-600" />
                    </div>
                    <h2 className="text-2xl font-bold text-neutral-800 mb-3">
                      No files detected
                    </h2>
                    <p className="text-neutral-600 mb-6 leading-relaxed">
                      Drop <strong className="text-primary-700">.pdf</strong>,{" "}
                      <strong className="text-primary-700">.txt</strong>, or{" "}
                      <strong className="text-primary-700">.docx</strong> files into{" "}
                      <code className="bg-olive-100 px-2 py-1 rounded font-mono text-sm text-primary-700">
                        SEFS_ROOT
                      </code>{" "}
                      to see them organized by semantic similarity.
                    </p>
                    <div className="bg-olive-100 border border-olive-200 rounded-lg px-6 py-4 text-sm text-neutral-700">
                      <strong className="text-primary-700">💡 How it works:</strong>{" "}
                      Files will be automatically processed, clustered by meaning, and
                      moved into semantic folders in real-time.
                    </div>
                  </div>
                </div>
              )}
            </div>
          </>
        ) : (
          <div className="flex-1 flex flex-col items-center justify-center bg-white">
            <div className="w-16 h-16 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin mb-6"></div>
            <h2 className="text-xl font-bold text-neutral-800 mb-2">
              Connecting to SEFS Backend...
            </h2>
            <p className="text-neutral-600 text-sm">
              Make sure the backend server is running on{" "}
              <code className="bg-olive-100 px-2 py-1 rounded font-mono text-primary-700">
                ws://localhost:8000/ws
              </code>
            </p>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
