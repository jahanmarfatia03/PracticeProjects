# 📊 Advanced Laptop Hardware Monitor
> A high-performance, full-stack system monitoring solution with anomaly detection and adaptive data sampling.

![React](https://img.shields.io/badge/Frontend-React%20%2B%20Tailwind%20CSS-blue)
![Python](https://img.shields.io/badge/Backend-FastAPI%20%2B%20Python-green)
![SQLite](https://img.shields.io/badge/Database-SQLite%20(WAL%20Mode)-orange)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)

## 📖 Overview
This project is an advanced hardware monitor designed to run continuously in the background, collecting granular system telemetry for real-time visualization and machine learning-based anomaly detection. 

Unlike standard task managers, this application leverages a **Split-Path Collection Engine** to ensure buttery-smooth UI updates (60fps feel) while conducting heavy deep-system analysis in the background without blocking the main event loop.

## ✨ Key Features
*   **Real-Time Dashboard**: 
    *   Responsive graphs for CPU, RAM, Disk, and Network I/O.
    *   Adaptive sampling rate (0.3s when active, 30s in background).
*   **Split-Path Collection Architecture**:
    *   **Fast Path (<50ms)**: Instant updates for vital metrics.
    *   **Heavy Path (Background)**: Deep analysis of GPU stats (NVML/WMI), Process memory walking, and Idle detection.
*   **🧠 Logic & Anomaly Detection**:
    *   **Thermal Throttling Detection**: Alerts when CPU temps impinge on performance.
    *   **Memory Leak Hunter**: Regression analysis on process memory usage over time.
    *   **Zombie Process Killer**: Identifies resource-heavy processes during user idle time.
*   **Persistent Data**:
    *   SQLite database with WAL (Write-Ahead Logging) mode for concurrent high-frequency read/writes.
*   **Seamless Integration**:
    *   Runs silently in the system tray/background.
    *   Auto-starts on Windows login.

## 🛠️ Technology Stack
### Frontend
*   **Framework**: React (Vite)
*   **Styling**: Tailwind CSS v4
*   **Visualization**: Chart.js

### Backend
*   **API**: FastAPI (Python)
*   **System Interface**: `psutil`, `pynvml` (NVIDIA), `wmi`, `win32api`
*   **Database**: `aiosqlite`

## 🚀 Installation & Setup
1.  **Install Dependencies**:
    ```bash
    pip install -r backend/requirements.txt
    cd frontend && npm install
    ```
2.  **Build Frontend**:
    ```bash
    cd frontend
    npm run build
    ```
3.  **Run Application**:
    *   **Development**: `uvicorn backend.main:app --reload`
    *   **Production**: Double-click `Hardware Monitor App` on Desktop.

## ⚙️ Configuration
*   **Shortcuts**: Run `setup_shortcuts.ps1` to generate Desktop and Startup shortcuts.
*   **Data Storage**: Metrics are stored in `data/monitor.db`.

## 🧠 Smart Features Detail
The system utilizes a `MetricAnalyzer` class that processes historical windows of data to flag:
*   `RAM_SPIKE`: Sudden >90% memory usage.
*   `MEMORY_LEAK_SUSPECT`: Process consistently increasing RAM usage over 50 samples.
*   `ZOMBIE_PROCESS`: High CPU/GPU usage detected while User Idle Time > 5 minutes.

---
*Created by Antigravity Agents.*
