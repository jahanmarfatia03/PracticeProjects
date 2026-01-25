import React from 'react';
import { Card, CardContent } from './ui/Card';

export default function ProcessList({ processes, type = "cpu", color = "cyan" }) {
    if (!processes || processes.length === 0) {
        return (
            <div className="text-slate-500 text-sm italic">
                No active process data available.
            </div>
        );
    }

    return (
        <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
            {processes.map((proc, idx) => (
                <div
                    key={proc.pid || idx}
                    className={`bg-slate-900/50 border border-slate-800 p-3 rounded hover:border-${color}-500/50 transition-all group relative overflow-hidden`}
                >
                    <div className={`absolute left-0 top-0 bottom-0 w-1 bg-${color}-500/20 group-hover:bg-${color}-500 transition-colors`} />

                    <div className="flex justify-between items-start mb-2">
                        <div className="font-bold text-slate-200 text-sm truncate w-24" title={proc.name}>
                            {proc.name}
                        </div>
                        <div className={`text-xs font-mono text-${color}-400`}>
                            {proc.pid}
                        </div>
                    </div>

                    <div className="space-y-1">
                        <div className="flex justify-between text-xs text-slate-400">
                            <span>{type === 'cpu' ? 'Load' : 'Mem'}</span>
                            <span className="text-white font-bold">
                                {type === 'cpu'
                                    ? `${proc.cpu_percent.toFixed(1)}%`
                                    : `${(proc.memory_bytes / 1024 / 1024).toFixed(0)} MB`
                                }
                            </span>
                        </div>
                        {/* Mini Bar */}
                        <div className="h-1 bg-slate-800 rounded-full overflow-hidden">
                            <div
                                className={`h-full bg-${color}-500 rounded-full`}
                                style={{
                                    width: type === 'cpu'
                                        ? `${Math.min(proc.cpu_percent, 100)}%`
                                        : `${Math.min((proc.memory_bytes / 1024 / 1024 / 1024) * 10, 100)}%` // Rough scale for Mem
                                }}
                            />
                        </div>
                    </div>
                </div>
            ))}
        </div>
    );
}
