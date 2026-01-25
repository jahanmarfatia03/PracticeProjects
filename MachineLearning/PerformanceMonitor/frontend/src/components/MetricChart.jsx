import React from 'react';
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Legend,
    Filler,
} from 'chart.js';
import { Line } from 'react-chartjs-2';

ChartJS.register(
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Legend,
    Filler
);

export default function MetricChart({ title, data, labels, color = 'rgb(53, 162, 235)' }) {
    const chartData = {
        labels,
        datasets: [
            {
                fill: true,
                label: title,
                data: data,
                borderColor: color,
                backgroundColor: color.replace('rgb', 'rgba').replace(')', ', 0.5)'),
                tension: 0.4, // Smooth curve
                pointRadius: 0, // Remove dots
            },
        ],
    };

    const options = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                position: 'top',
            },
            title: {
                display: true,
                text: title,
            },
        },
        scales: {
            y: {
                beginAtZero: true,
            },
            x: {
                display: false, // Hide x labels for cleaner look on live feeds usually
            }
        },
        animation: {
            duration: 0 // Disable animation for smoother updates
        }
    };

    return (
        <div className="w-full h-full relative">
            <Line options={options} data={chartData} />
        </div>
    );
}
