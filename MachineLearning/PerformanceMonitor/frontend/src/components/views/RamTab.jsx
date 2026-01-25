import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/Card';
import MetricChart from '../MetricChart';

export default function RamTab({ metrics, history }) {
    const topProcesses = metrics.top_processes ? JSON.parse(metrics.top_processes).top_memory : [];

    return (
        <div className="space-y-6">
            <Card>
                <CardHeader>
                    <CardTitle>RAM Usage History</CardTitle>
                </CardHeader>
                <CardContent>
                    <div className="h-64">
                        <MetricChart title="RAM Usage" data={history.ram} labels={history.timestamps} color="rgb(168, 85, 247)" />
                    </div>
                </CardContent>
            </Card>

            <Card>
                <CardHeader>
                    <CardTitle>Top Processes (Memory Usage)</CardTitle>
                </CardHeader>
                <CardContent>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
                        {topProcesses.map((proc, idx) => (
                            <div key={idx} className="bg-slate-900 border border-slate-800 p-4 rounded-lg hover:border-purple-500/50 transition-all group">
                                <div className="flex justify-between items-start mb-2">
                                    <div className="font-bold text-slate-200 truncate pr-2" title={proc.name}>
                                        {proc.name}
                                    </div>
                                    <div className="text-xs text-slate-500 font-mono">
                                        {proc.pid}
                                    </div>
                                </div>
                                <div className="flex items-end justify-between">
                                    <div className="text-xl font-light text-purple-400">
                                        {(proc.memory_bytes / 1024 / 1024).toFixed(0)}<span className="text-sm text-slate-600"> MB</span>
                                    </div>
                                </div>
                                <div className="w-full bg-slate-800 rounded-full h-1 mt-2">
                                    {/* Mock bar scale, assuming ~4GB max for visual scaling or relative to others? using simple % fallback or arbitrary scale */}
                                    {/* Let's just create a visual indicator relative to 1GB for effect, or log scale */}
                                    <div
                                        className="h-full bg-purple-500 group-hover:shadow-[0_0_8px_rgba(168,85,247,0.6)] transition-all rounded-full"
                                        style={{ width: `${Math.min((proc.memory_bytes / 1024 / 1024 / 2000) * 100, 100)}%` }}
                                    />
                                </div>
                            </div>
                        ))}
                        {topProcesses.length === 0 && (
                            <div className="col-span-full text-center text-slate-500 py-4">No process data available</div>
                        )}
                    </div>
                </CardContent>
            </Card>
        </div>
    );
}
