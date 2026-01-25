import { useState, useEffect } from 'react';

export function useMetrics() {
    const [metrics, setMetrics] = useState(null);
    const [history, setHistory] = useState({
        cpu: [],
        ram: [],
        disk: [],
        timestamps: []
    });
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const [isUsingMock, setIsUsingMock] = useState(false);

    const MAX_HISTORY = 30;

    useEffect(() => {
        const fetchMetrics = async () => {
            try {
                const response = await fetch('/stats/latest');
                if (!response.ok) throw new Error('Network error');
                const data = await response.json();

                setIsUsingMock(false);
                updateState(data);
            } catch (err) {
                setIsUsingMock(true);
                // Mock data logic
                const mockData = generateMockData();
                updateState(mockData);
            } finally {
                setLoading(false);
            }
        };

        const updateState = (data) => {
            setMetrics(data);

            setHistory(prev => {
                const timestamp = new Date().toLocaleTimeString();
                return {
                    cpu: [...prev.cpu, data.cpu_percent].slice(-MAX_HISTORY),
                    ram: [...prev.ram, data.ram_percent].slice(-MAX_HISTORY),
                    disk: [...prev.disk, data.disk_percent].slice(-MAX_HISTORY),
                    timestamps: [...prev.timestamps, timestamp].slice(-MAX_HISTORY)
                };
            });
        };

        const generateMockData = () => {
            // Sophisticated mock data matching metrics_dictionary.md
            return {
                timestamp: new Date().toISOString(),
                cpu_percent: 15 + Math.random() * 30,
                cpu_freq_current: 3200 + Math.random() * 200,
                cpu_temp: 45 + Math.random() * 10,
                ram_total: 32000000000, // 32 GB
                ram_available: 16000000000 - (Math.random() * 1000000000),
                ram_percent: 45 + Math.random() * 5,
                disk_percent: 60,
                disk_io: JSON.stringify({
                    "C:": { read: Math.floor(Math.random() * 1000000), write: Math.floor(Math.random() * 500000) },
                    "D:": { read: 0, write: Math.floor(Math.random() * 1000) }
                }),
                net_io: JSON.stringify({
                    "Ethernet": { sent: Math.floor(Math.random() * 5000000), recv: Math.floor(Math.random() * 10000000) },
                    "Wi-Fi": { sent: 0, recv: 0 }
                }),
                gpu_stats: JSON.stringify([
                    {
                        id: 0, name: "NVIDIA GeForce RTX 4090",
                        utilization_gpu: 30 + Math.random() * 40, utilization_mem: 40,
                        temperature: 65, power_watts: 150,
                        memory_total: 25769803776, memory_used: 12000000000
                    },
                    {
                        id: 1, name: "Integrated Graphics",
                        utilization_gpu: 5, utilization_mem: 10,
                        temperature: 40, power_watts: 15,
                        memory_total: 8000000000, memory_used: 1000000000
                    }
                ]),
                battery_percent: 98,
                battery_plugged: true,
                system_stats: JSON.stringify({
                    process_count: 245,
                    ctx_switches: 150000 + Math.floor(Math.random() * 1000),
                    interrupts: 85000 + Math.floor(Math.random() * 500),
                    up_time: 3600
                }),
                top_processes: JSON.stringify({
                    top_cpu: [
                        { pid: 1234, name: "chrome.exe", cpu_percent: 12.5, memory_bytes: 500000000 },
                        { pid: 5678, name: "python.exe", cpu_percent: 8.2, memory_bytes: 20000000 },
                        { pid: 9999, name: "vmmem", cpu_percent: 5.1, memory_bytes: 4000000000 },
                        { pid: 1111, name: "steam.exe", cpu_percent: 1.2, memory_bytes: 300000000 },
                        { pid: 2222, name: "discord.exe", cpu_percent: 0.8, memory_bytes: 400000000 }
                    ],
                    top_memory: [
                        { pid: 9999, name: "vmmem", cpu_percent: 5.1, memory_bytes: 4000000000 },
                        { pid: 1234, name: "chrome.exe", cpu_percent: 12.5, memory_bytes: 500000000 },
                        { pid: 3333, name: "idea64.exe", cpu_percent: 0.1, memory_bytes: 2500000000 },
                        { pid: 4444, name: "teams.exe", cpu_percent: 0.5, memory_bytes: 800000000 },
                        { pid: 5555, name: "explorer.exe", cpu_percent: 0.1, memory_bytes: 150000000 }
                    ]
                }),
                is_anomaly: Math.random() > 0.90, // Increased frequency for testing
                anomalies: [
                    { type: "THERMAL_THROTTLING", severity: "high", description: "CPU throttling detected (Freq drop > 20%)", z_score: 4.2 },
                    { type: "RAM_SPIKE", severity: "medium", description: "Sudden RAM usage increase detected (+1.5GB/s)", z_score: 3.1 }
                ]
            };
        };

        const interval = setInterval(fetchMetrics, 2000);
        return () => clearInterval(interval);
    }, []);

    return { metrics, history, loading, error, isUsingMock };
}
