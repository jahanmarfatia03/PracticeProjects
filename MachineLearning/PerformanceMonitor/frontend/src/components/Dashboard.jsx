import React, { useState } from 'react';
import { useMetrics } from '../hooks/useMetrics';
import { Tabs, TabsList, TabsTrigger, TabsContent } from './ui/Tabs';
import { Card, CardContent, CardHeader, CardTitle } from './ui/Card';
import { Activity, Cpu, CircuitBoard, HardDrive, AlertTriangle, Zap } from 'lucide-react';
import OverviewTab from './views/OverviewTab';
import GPUTab from './views/GPUTab';
import CpuTab from './views/CpuTab';
import RamTab from './views/RamTab';

export default function Dashboard() {
    const { metrics, history, isUsingMock } = useMetrics();
    const [viewMode, setViewMode] = useState('percent'); // 'percent' | 'raw'
    const [activeTab, setActiveTab] = useState("overview");

    if (!metrics) return <div className="text-cyan-500 p-10 text-center animate-pulse">Initializing System Link...</div>;

    const navTo = (tab) => setActiveTab(tab);

    return (
        <div className="min-h-screen bg-slate-950 text-slate-50 p-6 font-mono selection:bg-cyan-500/30">
            <header className="mb-8 flex justify-between items-center border-b border-slate-800 pb-4">
                <div>
                    <h1 className="text-4xl font-black tracking-tighter text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-purple-500 uppercase">
                        Command Center V.4
                    </h1>
                    <div className="flex items-center gap-4 mt-2">
                        <div className="flex items-center gap-2">
                            <span className={`h-2 w-2 rounded-full ${isUsingMock ? 'bg-yellow-500' : 'bg-green-500'} animate-pulse`} />
                            <span className="text-xs text-slate-400 tracking-widest uppercase">
                                {isUsingMock ? 'SIMULATION MODE' : 'SYSTEM ONLINE'}
                            </span>
                        </div>

                        {/* Battery Status */}
                        {metrics.battery_percent !== undefined && (
                            <div className="flex items-center gap-2 text-xs text-slate-400">
                                <span className={metrics.battery_plugged ? "text-green-400" : "text-yellow-400"}>
                                    {metrics.battery_plugged ? "⚡" : "🔋"}
                                </span>
                                <span>{metrics.battery_percent.toFixed(0)}%</span>
                            </div>
                        )}

                        {metrics.is_anomaly && (
                            <span className="bg-red-500/10 text-red-500 text-xs px-2 py-0.5 rounded border border-red-500/50 animate-bounce">
                                ⚠ ANOMALY DETECTED
                            </span>
                        )}
                    </div>
                </div>

                <div className="flex gap-2">
                    <button
                        onClick={() => setViewMode(prev => prev === 'percent' ? 'raw' : 'percent')}
                        className="px-4 py-2 bg-slate-900 border border-slate-700 rounded hover:border-cyan-500 text-xs uppercase tracking-widest transition-all"
                    >
                        View: <span className="text-cyan-400">{viewMode}</span>
                    </button>
                </div>
            </header>

            <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
                <TabsList className="bg-slate-900/50 border border-slate-800 p-1 rounded-lg">
                    <TabsTrigger value="overview" className="gap-2"><Activity size={16} /> Overview</TabsTrigger>
                    <TabsTrigger value="cpu" className="gap-2"><Cpu size={16} /> CPU</TabsTrigger>
                    <TabsTrigger value="ram" className="gap-2"><Zap size={16} /> RAM</TabsTrigger>
                    <TabsTrigger value="gpu" className="gap-2"><CircuitBoard size={16} /> GPU</TabsTrigger>
                    <TabsTrigger value="storage" className="gap-2"><HardDrive size={16} /> Storage</TabsTrigger>
                    <TabsTrigger value="network" className="gap-2"><Activity size={16} /> Network</TabsTrigger>
                    <TabsTrigger value="alerts" className="gap-2 text-red-400 hover:text-red-300"><AlertTriangle size={16} /> Alerts</TabsTrigger>
                </TabsList>

                <TabsContent value="overview" className="space-y-4">
                    <OverviewTab metrics={metrics} history={history} viewMode={viewMode} onNavigate={navTo} />
                </TabsContent>

                <TabsContent value="cpu">
                    <CpuTab metrics={metrics} history={history} />
                </TabsContent>

                <TabsContent value="ram">
                    <RamTab metrics={metrics} history={history} />
                </TabsContent>

                <TabsContent value="gpu">
                    <GPUTab metrics={metrics} viewMode={viewMode} history={history} />
                </TabsContent>

                <TabsContent value="storage">
                    <Card>
                        <CardHeader><CardTitle>Storage I/O</CardTitle></CardHeader>
                        <CardContent>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                {metrics.disk_io && Object.entries(JSON.parse(metrics.disk_io) || {}).map(([disk, io]) => (
                                    <div key={disk} className="bg-slate-900 p-4 rounded border border-slate-800">
                                        <div className="text-cyan-400 font-bold mb-2">{disk}</div>
                                        <div className="grid grid-cols-2 gap-2 text-sm">
                                            <div className="text-slate-400">Read:</div>
                                            <div className="text-right font-mono text-emerald-400">{(io.read / 1024 / 1024).toFixed(2)} MB/s</div>
                                            <div className="text-slate-400">Write:</div>
                                            <div className="text-right font-mono text-blue-400">{(io.write / 1024 / 1024).toFixed(2)} MB/s</div>

                                        </div>
                                    </div>
                                ))}
                            </div>
                        </CardContent>
                    </Card>
                </TabsContent>

                <TabsContent value="network">
                    <Card>
                        <CardHeader><CardTitle>Network Traffic</CardTitle></CardHeader>
                        <CardContent>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                {metrics.net_io && Object.entries(JSON.parse(metrics.net_io) || {}).map(([iface, io]) => (
                                    <div key={iface} className="bg-slate-900 p-4 rounded border border-slate-800">
                                        <div className="text-purple-400 font-bold mb-2">{iface}</div>
                                        <div className="grid grid-cols-2 gap-2 text-sm">
                                            <div className="text-slate-400">Sent:</div>
                                            <div className="text-right font-mono text-pink-400">{(io.sent / 1024).toFixed(2)} KB</div>
                                            <div className="text-slate-400">Recv:</div>
                                            <div className="text-right font-mono text-cyan-400">{(io.recv / 1024).toFixed(2)} KB</div>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </CardContent>
                    </Card>
                </TabsContent>

                <TabsContent value="alerts">
                    <Card className="border-red-900/50">
                        <CardHeader><CardTitle className="text-red-400">System Anomalies</CardTitle></CardHeader>
                        <CardContent>
                            {metrics.anomalies && metrics.anomalies.length > 0 ? (
                                <div className="space-y-4">
                                    {metrics.anomalies.map((anomaly, idx) => (
                                        <div key={idx} className="bg-red-950/20 border border-red-900/50 p-4 rounded flex items-start gap-4">
                                            <AlertTriangle className="text-red-500 shrink-0" />
                                            <div>
                                                <div className="font-bold text-red-400">{anomaly.type}</div>
                                                <div className="text-sm text-red-200">{anomaly.description}</div>
                                                <div className="text-xs text-red-500 mt-2 font-mono">Severity: {anomaly.severity?.toUpperCase()} | Z-Score: {anomaly.z_score}</div>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            ) : (
                                <div className="text-center p-10 text-emerald-500/50">
                                    <div className="text-4xl mb-2">✓</div>
                                    No Active Anomalies
                                </div>
                            )}
                        </CardContent>
                    </Card>
                </TabsContent>

            </Tabs>
        </div>
    );
}

