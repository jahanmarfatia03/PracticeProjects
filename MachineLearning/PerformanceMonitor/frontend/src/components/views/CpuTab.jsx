import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/Card';
import MetricChart from '../MetricChart';

export default function CpuTab({ metrics, history }) {
    const topProcesses = metrics.top_processes ? JSON.parse(metrics.top_processes).top_cpu : [];

    return (
        <div className="space-y-6">
            <Card>
                <CardHeader>
                    <CardTitle>CPU Load History</CardTitle>
                </CardHeader>
                <CardContent>
                    <div className="h-64">
                        <MetricChart title="CPU Load" data={history.cpu} labels={history.timestamps} color="rgb(34, 211, 238)" />
                    </div>
                </CardContent>
            </Card>

            <Card>
                <CardHeader>
                    <CardTitle>Top Processes (CPU Usage)</CardTitle>
                </CardHeader>
                <CardContent>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
                        {topProcesses.map((proc, idx) => (
                            <div key={idx} className="bg-slate-900 border border-slate-800 p-4 rounded-lg hover:border-cyan-500/50 transition-all group">
                                <div className="flex justify-between items-start mb-2">
                                    <div className="font-bold text-slate-200 truncate pr-2" title={proc.name}>
                                        {proc.name}
                                    </div>
                                    <div className="text-xs text-slate-500 font-mono">
                                        {proc.pid}
                                    </div>
                                </div>
                                <div className="flex items-end justify-between">
                                    <div className="text-2xl font-light text-cyan-400">
                                        {proc.cpu_percent.toFixed(1)}<span className="text-sm text-slate-600">%</span>
                                    </div>
                                    <div className="h-1 w-12 bg-slate-800 rounded overflow-hidden mb-1.5">
                                        <div
                                            className="h-full bg-cyan-500 group-hover:shadow-[0_0_8px_rgba(34,211,238,0.6)] transition-all"
                                            style={{ width: `${Math.min(proc.cpu_percent, 100)}%` }}
                                        />
                                    </div>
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
