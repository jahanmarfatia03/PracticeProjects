import React from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '../ui/Card';
import MetricChart from '../MetricChart';

export default function OverviewTab({ metrics, history, viewMode, onNavigate }) {

    const StatCard = ({ title, value, subtext, color = "cyan", targetTab }) => (
        <Card
            className="relative overflow-hidden group cursor-pointer hover:border-slate-600 transition-all"
            onClick={() => targetTab && onNavigate(targetTab)}
        >
            <div className={`absolute top-0 right-0 p-3 opacity-10 group-hover:opacity-20 transition-opacity bg-${color}-500 blur-xl rounded-full w-24 h-24 -mt-8 -mr-8 pointer-events-none`} />
            <CardHeader className="pb-2">
                <CardTitle className="text-sm uppercase tracking-widest text-slate-400">{title}</CardTitle>
            </CardHeader>
            <CardContent>
                <div className="text-3xl font-light text-slate-50">
                    {value}
                </div>
                <p className="text-xs text-slate-500 mt-1">{subtext}</p>
            </CardContent>
        </Card>
    );

    const sysStats = metrics.system_stats ? JSON.parse(metrics.system_stats) : {};

    return (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <StatCard
                title="CPU Load"
                value={viewMode === 'percent' ? `${metrics.cpu_percent.toFixed(1)}%` : `${metrics.cpu_freq_current.toFixed(0)} MHz`}
                subtext="Total Load"
                color="cyan"
                targetTab="cpu"
            />
            <StatCard
                title="RAM Usage"
                value={viewMode === 'percent' ? `${metrics.ram_percent.toFixed(1)}%` : `${(metrics.ram_available / 1024 / 1024 / 1024).toFixed(1)} GB Free`}
                subtext="System Memory"
                color="purple"
                targetTab="ram"
            />
            <StatCard
                title="Disk Activity"
                value={`${metrics.disk_percent}%`}
                subtext="Volume Utilization"
                color="emerald"
                targetTab="storage"
            />
            <StatCard
                title="System Status"
                value={metrics.is_anomaly ? "CRITICAL" : "NOMINAL"}
                subtext={`Procs: ${sysStats.process_count || '?'} | Int: ${sysStats.interrupts || '?'}`}
                color={metrics.is_anomaly ? "red" : "blue"}
                targetTab="alerts"
            />

            {/* Main Chart Area */}
            <Card className="col-span-1 md:col-span-4 h-80">
                <CardHeader>
                    <CardTitle>Live Telemetry</CardTitle>
                </CardHeader>
                <CardContent className="h-64">
                    {/* Reuse the chart but perhaps with multiple datasets eventually */}
                    <MetricChart
                        title="Combined Load"
                        data={history.cpu}
                        labels={history.timestamps}
                        color="rgb(168, 85, 247)" // Purple 
                    />
                </CardContent>
            </Card>
        </div>
    );
}
