/**
 * Visualization Mode Switcher
 * Allows switching between 2D, 3D, Tree, Force, and Heatmap views
 */

import React from 'react';
import { Box, Boxes, GitBranch, Orbit, Grid3x3 } from 'lucide-react';

export type VisualizationMode = '2D' | '3D' | 'Tree' | 'Force' | 'Heatmap';

interface VisualizationSwitcherProps {
    mode: VisualizationMode;
    onModeChange: (mode: VisualizationMode) => void;
}

const VisualizationSwitcher: React.FC<VisualizationSwitcherProps> = ({ mode, onModeChange }) => {
    const modes: { value: VisualizationMode; icon: React.ReactNode; label: string }[] = [
        { value: '2D', icon: <Box className="w-4 h-4" />, label: '2D Grid' },
        { value: '3D', icon: <Boxes className="w-4 h-4" />, label: '3D Space' },
        { value: 'Force', icon: <Orbit className="w-4 h-4" />, label: 'Force Graph' },
        { value: 'Tree', icon: <GitBranch className="w-4 h-4" />, label: 'Tree View' },
        { value: 'Heatmap', icon: <Grid3x3 className="w-4 h-4" />, label: 'Heatmap' },
    ];

    return (
        <div className="fixed bottom-6 right-6 z-50 bg-white rounded-xl shadow-lg border border-olive-200 overflow-hidden">
            <div className="flex flex-col gap-0">
                {modes.map((m) => (
                    <button
                        key={m.value}
                        onClick={() => onModeChange(m.value)}
                        className={`
                            flex items-center gap-3 px-4 py-3 transition-all duration-200
                            ${mode === m.value
                                ? 'bg-primary-600 text-white'
                                : 'bg-white text-neutral-700 hover:bg-olive-50'
                            }
                            ${m.value !== 'Heatmap' ? 'border-b border-olive-100' : ''}
                        `}
                        title={m.label}
                    >
                        <div className={`${mode === m.value ? 'text-white' : 'text-primary-600'}`}>
                            {m.icon}
                        </div>
                        <span className="text-sm font-semibold whitespace-nowrap">{m.label}</span>
                    </button>
                ))}
            </div>
        </div>
    );
};

export default VisualizationSwitcher;
