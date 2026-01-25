import React, { useMemo, useState, useEffect } from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '../ui/Card';
import MetricChart from '../MetricChart';

export default function GPUTab({ metrics, viewMode }) {
    const [history, setHistory] = useState({});

    const gpus = useMemo(() => {
        try {
            return typeof metrics.gpu_stats === 'string'
                ? JSON.parse(metrics.gpu_stats)
                : metrics.gpu_stats || [];
        } catch (e) {
            return [];
        }
    }, [metrics.gpu_stats]);

    // Maintain local history for GPU graphs since backend main history might not have per-gpu tracks yet
    useEffect(() => {
        if (!gpus.length) return;

        setHistory(prev => {
            const next = { ...prev };
            const timestamp = new Date().toLocaleTimeString();

            gpus.forEach(gpu => {
                const id = gpu.id;
                if (!next[id]) next[id] = { data: [], labels: [] };

                const util = gpu.utilization_gpu || 0;

                next[id].data = [...(next[id].data || []), util].slice(-30);
                next[id].labels = [...(next[id].labels || []), timestamp].slice(-30);
            });
            return next;
        });
    }, [metrics.gpu_stats]); // Update when stats update

    if (!gpus.length) {
        return (
            <Card className="border-dashed border-slate-800 bg-transparent text-center p-10">
                <div className="text-slate-500">No GPUs Detected</div>
            </Card>
        )
    }

    return (
        <div className="space-y-6">
            {gpus.map((gpu, idx) => {
                const gpuHistory = history[gpu.id] || { data: [], labels: [] };

                return (
                    <Card key={idx} className="group hover:border-cyan-500/50 transition-all overflow-hidden">
                        <div className="absolute top-0 right-0 p-20 bg-cyan-500/5 blur-[100px] rounded-full pointer-events-none" />

                        <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2 relative z-10">
                            <div className="flex items-center gap-3">
                                <div className="h-2 w-2 bg-cyan-400 rounded-full animate-pulse" />
                                <CardTitle className="text-lg text-white tracking-wide">{gpu.name || `GPU ${idx}`}</CardTitle>
                            </div>
                            <div className="text-xs text-slate-500 font-mono border border-slate-800 px-2 py-1 rounded">
                                {gpu.source} | ID: {gpu.id}
                            </div>
                        </CardHeader>

                        <CardContent className="relative z-10">
                            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                                {/* Stats Column */}
                                <div className="space-y-6">
                                    {/* Core Gauge */}
                                    <div>
                                        <div className="flex items-center justify-between mb-2">
                                            <span className="text-slate-400 text-sm">Core Load</span>
                                            <span className="text-3xl font-light text-cyan-400">
                                                {gpu.utilization_gpu?.toFixed(0)}<span className="text-sm text-slate-500">%</span>
                                            </span>
                                        </div>
                                        <div className="w-full bg-slate-900 rounded-full h-1.5 overflow-hidden">
                                            <div
                                                className="bg-cyan-500 h-full rounded-full shadow-[0_0_10px_rgba(34,211,238,0.5)] transition-all duration-500"
                                                style={{ width: `${Math.min(gpu.utilization_gpu || 0, 100)}%` }}
                                            />
                                        </div>
                                    </div>

                                    {/* VRAM Gauge */}
                                    <div>
                                        <div className="flex items-center justify-between mb-2">
                                            <span className="text-slate-400 text-sm">VRAM Usage</span>
                                            <span className="text-xl font-mono text-purple-400">
                                                {viewMode === 'percent'
                                                    ? `${((gpu.memory_used / (gpu.memory_total || 1)) * 100).toFixed(1)}%`
                                                    : `${(gpu.memory_used / 1024).toFixed(1)} GB`
                                                }
                                            </span>
                                        </div>
                                        <div className="w-full bg-slate-900 rounded-full h-1.5 overflow-hidden">
                                            <div
                                                className="bg-purple-500 h-full rounded-full transition-all duration-500"
                                                style={{ width: `${Math.min((gpu.memory_used / (gpu.memory_total || 1)) * 100, 100)}%` }}
                                            />
                                        </div>
                                        <div className="text-right text-xs text-slate-600 mt-1">
                                            Total: {(gpu.memory_total / 1024).toFixed(1)} GB
                                        </div>
                                    </div>

                                    {/* Temp & Power */}
                                    <div className="grid grid-cols-2 gap-4 pt-4 border-t border-slate-800/50">
                                        <div>
                                            <div className="text-xs text-slate-500 uppercase tracking-wider mb-1">Temp</div>
                                            <div className="font-mono text-lg flex items-center gap-2">
                                                <span className={gpu.temperature > 80 ? "text-red-400" : "text-emerald-400"}>
                                                    {gpu.temperature}°C
                                                </span>
                                            </div>
                                        </div>
                                        <div>
                                            <div className="text-xs text-slate-500 uppercase tracking-wider mb-1">Power</div>
                                            <div className="font-mono text-lg text-amber-400">
                                                {gpu.power_watts?.toFixed(1) || 0} W
                                            </div>
                                        </div>
                                    </div>
                                </div>

                                {/* Graph Column (Spans 2 cols on large screens) */}
                                <div className="lg:col-span-2 h-64 bg-slate-900/30 rounded-xl border border-slate-800/50 p-4">
                                    <MetricChart
                                        title="GPU Utilization History"
                                        data={gpuHistory.data}
                                        labels={gpuHistory.labels}
                                        color="rgb(34, 211, 238)"
                                    />
                                </div>
                            </div>
                        </CardContent>
                    </Card>
                );
            })}
        </div>
    );
}
