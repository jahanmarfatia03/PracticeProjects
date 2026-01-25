from typing import List, Dict, Any, Optional
import statistics

class MetricAnalyzer:
    def __init__(self):
        self.ram_z_threshold = 3.0
        self.temp_threshold_c = 80.0
        self.freq_drop_ratio = 0.9  # Flag if freq drops below 90% of average

    def calculate_z_score(self, current_value: float, history: List[float]) -> float:
        """
        Calculates the Z-score for a given value based on history.
        Formula: Z = (x - mean) / std_dev
        """
        if len(history) < 2:
            return 0.0
        
        try:
            mean = statistics.mean(history)
            stdev = statistics.stdev(history)
            
            if stdev == 0:
                return 0.0
                
            return (current_value - mean) / stdev
        except statistics.StatisticsError:
            return 0.0

    def detect_thermal_throttling(self, current_freq: float, current_temp: float, history_freq: List[float]) -> bool:
        """
        Flags if CPU Frequency drops while Temperature is above a 80°C threshold.
        """
        if current_temp <= self.temp_threshold_c:
            return False
            
        if not history_freq:
            return False
            
        try:
            avg_freq = statistics.mean(history_freq)
            # If current frequency is significantly lower than average while hot, it's likely throttling
            if current_freq < (avg_freq * self.freq_drop_ratio):
                return True
        except statistics.StatisticsError:
            pass
            
        return False

    def analyze(self, current_metrics: Dict[str, Any], history_metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyzes current metrics against history to detect anomalies.
        """
        results = {
            "is_anomaly": False,
            "anomalies": []
        }
        
        if not current_metrics:
            return results

        # 1. Z-score for RAM spikes
        # We need to extract the history values for RAM
        # Assuming metric keys match the database columns/schema
        ram_key = 'ram_percent'
        if ram_key in current_metrics:
            ram_history = [
                m[ram_key] for m in history_metrics 
                if m.get(ram_key) is not None
            ]
            
            current_ram = current_metrics[ram_key]
            z_score = self.calculate_z_score(current_ram, ram_history)
            
            if abs(z_score) > self.ram_z_threshold:
                results["is_anomaly"] = True
                results["anomalies"].append({
                    "type": "RAM_SPIKE",
                    "severity": "high" if abs(z_score) > 4 else "medium",
                    "description": f"RAM usage spike detected (Z-score: {z_score:.2f})",
                    "z_score": z_score
                })

        # 2. Thermal Throttling
        temp_key = 'cpu_temp'
        freq_key = 'cpu_freq_current'
        
        if temp_key in current_metrics and freq_key in current_metrics:
            current_temp = current_metrics[temp_key]
            current_freq = current_metrics[freq_key]
            
            # Use history for frequency baseline
            freq_history = [
                m[freq_key] for m in history_metrics 
                if m.get(freq_key) is not None
            ]
            
            if self.detect_thermal_throttling(current_freq, current_temp, freq_history):
                results["is_anomaly"] = True
                results["anomalies"].append({
                    "type": "THERMAL_THROTTLING",
                    "severity": "critical",
                    "description": f"Thermal throttling detected: Temp {current_temp}°C, Freq {current_freq}MHz"
                })

    def detect_memory_leak(self, current_procs: List[Dict], history_metrics: List[Dict[str, Any]]) -> List[Dict]:
        """
        Detects if specific processes are monotonically increasing in memory usage.
        """
        leaks = []
        if not current_procs:
            return leaks
            
        # We need historical top processes to compare
        # Extract historic 'top_processes' JSON -> dict list
        history_proc_snapshots = []
        for m in history_metrics:
            if m.get('top_processes'):
                try:
                    # Depending on how it's stored/retrieved (string or dict)
                    import json
                    val = m['top_processes']
                    if isinstance(val, str):
                        data = json.loads(val)
                    else:
                        data = val
                    if data and 'top_memory' in data:
                        history_proc_snapshots.append(data['top_memory'])
                except: pass

        if len(history_proc_snapshots) < 10:
            return leaks

        # Check each current top process
        for curr in current_procs:
            pid = curr['pid']
            name = curr['name']
            curr_mem = curr['memory_bytes']
            
            # Trace back in history
            history_values = []
            for snapshot in history_proc_snapshots:
                # Find this pid in snapshot
                match = next((p for p in snapshot if p['pid'] == pid), None)
                if match:
                    history_values.append(match['memory_bytes'])
            
            if len(history_values) < 10:
                continue

            # Heuristic: Monotonic increase or significant slope
            # Simple check: Is each point >= previous point (mostly)?
            # Allow some jitter, but trend should be up
            
            # Linear Regression Slope
            n = len(history_values)
            xs = range(n)
            ys = history_values
            
            try:
                slope = statistics.linear_regression(xs, ys).slope
            except AttributeError:
                # Fallback for older python
                mean_x = statistics.mean(xs)
                mean_y = statistics.mean(ys)
                numer = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
                denom = sum((x - mean_x) ** 2 for x in xs)
                slope = numer / denom if denom != 0 else 0

            # If slope is positive and significant (e.g. > 100KB per step avg)
            # 100KB = 102400 bytes. 
            if slope > 102400: 
                leaks.append({
                     "type": "MEMORY_LEAK_SUSPECT",
                     "severity": "medium",
                     "description": f"Process '{name}' (PID {pid}) memory increasing at {slope/1024:.1f} KB/tick",
                     "pid": pid,
                     "process_name": name
                })
        return leaks

    def detect_zombie_process(self, current_metrics: Dict[str, Any]) -> List[Dict]:
        """
        Detects high resource usage while user is idle.
        """
        zombies = []
        idle_seconds = current_metrics.get("user_idle_seconds", 0)
        
        # Threshold: 5 minutes idle
        if idle_seconds < 300:
            return zombies

        # Check for High Global CPU/GPU
        cpu_high = current_metrics.get("cpu_percent", 0) > 80
        
        # Check GPU
        gpu_high = False
        gpu_stats = current_metrics.get("gpu_stats", [])
        if isinstance(gpu_stats, str):
            import json
            try: gpu_stats = json.loads(gpu_stats)
            except: gpu_stats = []
            
        for gpu in gpu_stats:
            if gpu.get("utilization_gpu", 0) > 80:
                gpu_high = True
                break
        
        if cpu_high or gpu_high:
             zombies.append({
                 "type": "ZOMBIE_PROCESS",
                 "severity": "high",
                 "description": f"High System Load ({'CPU' if cpu_high else ''} {'GPU' if gpu_high else ''}) detected while user is Idle ({int(idle_seconds)}s). Potential hidden miner or hung process."
             })
             
        return zombies

    def analyze(self, current_metrics: Dict[str, Any], history_metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyzes current metrics against history to detect anomalies.
        """
        results = {
            "is_anomaly": False,
            "anomalies": []
        }
        
        if not current_metrics:
            return results

        # 1. Z-score for RAM spikes
        # We need to extract the history values for RAM
        # Assuming metric keys match the database columns/schema
        ram_key = 'ram_percent'
        if ram_key in current_metrics:
            ram_history = [
                m[ram_key] for m in history_metrics 
                if m.get(ram_key) is not None
            ]
            
            current_ram = current_metrics[ram_key]
            z_score = self.calculate_z_score(current_ram, ram_history)
            
            if abs(z_score) > self.ram_z_threshold:
                results["is_anomaly"] = True
                results["anomalies"].append({
                    "type": "RAM_SPIKE",
                    "severity": "high" if abs(z_score) > 4 else "medium",
                    "description": f"RAM usage spike detected (Z-score: {z_score:.2f})",
                    "z_score": z_score
                })

        # 2. Thermal Throttling
        temp_key = 'cpu_temp'
        freq_key = 'cpu_freq_current'
        
        if temp_key in current_metrics and freq_key in current_metrics:
            current_temp = current_metrics[temp_key]
            current_freq = current_metrics[freq_key]
            
            # Use history for frequency baseline
            freq_history = [
                m[freq_key] for m in history_metrics 
                if m.get(freq_key) is not None
            ]
            
            if self.detect_thermal_throttling(current_freq, current_temp, freq_history):
                results["is_anomaly"] = True
                results["anomalies"].append({
                    "type": "THERMAL_THROTTLING",
                    "severity": "critical",
                    "description": f"Thermal throttling detected: Temp {current_temp}°C, Freq {current_freq}MHz"
                })

        # 3. Memory Leaks
        try:
            top_proc_json = current_metrics.get("top_processes")
            if top_proc_json:
                import json
                if isinstance(top_proc_json, str):
                   top_proc_data = json.loads(top_proc_json)
                else:
                   top_proc_data = top_proc_json
                   
                if top_proc_data and "top_memory" in top_proc_data:
                    leaks = self.detect_memory_leak(top_proc_data["top_memory"], history_metrics)
                    if leaks:
                        results["is_anomaly"] = True
                        results["anomalies"].extend(leaks)
        except Exception:
            pass

        # 4. Zombie Processes
        try:
            zombies = self.detect_zombie_process(current_metrics)
            if zombies:
                results["is_anomaly"] = True
                results["anomalies"].extend(zombies)
        except Exception:
            pass

        return results

# Suggestions for other predictions:
# 1. Disk Usage Trend: Linear regression on disk_used to predict when disk will be full.
# 2. Battery Drain Rate: Calculate slope of battery_percent over time to estimate remaining life more accurately.
# 3. Network Traffic Anomalies: Detect sudden spikes in upload/download bandwidth usage.
# 4. Fan Failure Prediction: If High Temp and Fan Speed is 0 or very low.
