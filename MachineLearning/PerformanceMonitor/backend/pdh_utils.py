import win32pdh
import winreg
import logging
import time
import psutil

logger = logging.getLogger(__name__)

def get_luid_map():
    """
    Scans registry to map LUID (as found in PDH) to Device Name.
    Returns: { "0x00000000_0x1234AB": "Device Name" }
    """
    mapping = {}
    try:
        # Open Display Class key
        key_path = r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path) as class_key:
            count = winreg.QueryInfoKey(class_key)[0]
            for i in range(count):
                sub_key_name = winreg.EnumKey(class_key, i)
                with winreg.OpenKey(class_key, sub_key_name) as sub_key:
                    try:
                        # Get Name
                        name, _ = winreg.QueryValueEx(sub_key, "DriverDesc")
                        
                        # Get LUID (Available in newer drivers? Or generally available?)
                        # Sometimes stored as "UserModeDriverGUID" or check "AdapterString"
                        # Actually, "MatchingDeviceId" helps link to PCI, but LUID is best.
                        # Some keys have "Luid" (REG_APP_HIVE output?) or "UserModeLuid"?
                        # Let's try finding "Luid" value.
                        # Note: If regular "Luid" isn't there, this fallback is tricky.
                        # We try to trust standard location.
                        # If not in registry, our map will be partial.
                        # But wait, PDH instance names are 0xHigh_0xLow.
                        # WMI usually connects PNPDeviceID -> LUID via syscalls.
                        # Let's try to read "UserModeLuid" or just "Luid".
                        
                        # Trying common registry value names for LUID
                        raw_luid = None
                        for val in ["Luid", "UserModeLuid"]:
                            try:
                                raw_luid, _ = winreg.QueryValueEx(sub_key, val)
                                break
                            except: pass
                        
                        if raw_luid:
                            # It's likely a 64-bit int or binary?
                            # If binary (usually 8 bytes usually? Or 4?)
                            # If it's an integer (REG_QWORD)
                            if isinstance(raw_luid, int):
                                low = raw_luid & 0xFFFFFFFF
                                high = (raw_luid >> 32) & 0xFFFFFFFF
                                luid_str = f"0x{high:08x}_0x{low:08x}" # PDH uses lowercase hex usually? Or uppercase? Discover script showed Uppercase in second part/mixed?
                                # PDH output: luid_0x00000000_0x000119B4 (uppercase hex digits?)
                                # Let's format carefully: 0x{:08X}_0x{:08X}
                                # Check discover output: "0x00000000_0x000119B4"
                                luid_str = f"0x{high:08X}_0x{low:08X}"
                                mapping[luid_str] = name
                    except Exception:
                        pass
    except Exception as e:
        logger.error(f"Registry LUID map error: {e}")
    return mapping

def get_dwm_pid():
    for p in psutil.process_iter(['name']):
        if p.info['name'] and 'dwm' in p.info['name'].lower():
            return p.pid
    return None

class PdhGpuCollector:
    def __init__(self):
        self.query = None
        self.counters = {} # { luid: [handles] }
        self.luid_pids = {} # { luid: set(pids) }
        self.luid_names = get_luid_map()
        self.primary_luid = None
        self.initialized = False

    def initialize(self):
        try:
            win32pdh.EnumObjects(None, None, win32pdh.PERF_DETAIL_WIZARD)
            self.query = win32pdh.OpenQuery()
            self._refresh_counters()
            
            # Heuristic: Find DWM (Desktop Window Manager)
            dwm_pid = get_dwm_pid()
            if dwm_pid:
                for luid, pids in self.luid_pids.items():
                    if str(dwm_pid) in pids:
                        self.primary_luid = luid
                        break
            
            self.initialized = True
        except Exception as e:
            logger.error(f"PDH Init Error: {e}")

    def _refresh_counters(self):
        # Clear old
        # (Naive refresh: creates new query logic or just adds missing?)
        # For simplicity, we scan once on startup. 
        # Dynamic GPU attachment (eGPU) might need loop refresh, ignoring for now.
        
        try:
            # Enum Instances of GPU Engine
            # We look for: \GPU Engine(*)\Utilization Percentage
            obj_name = "GPU Engine"
            counters, instances = win32pdh.EnumObjectItems(None, None, obj_name, win32pdh.PERF_DETAIL_WIZARD)
            
            # Group instances by LUID
            # Instance format: pid_XXXX_luid_0xAAAA_0xBBBB_...
            for instance in instances:
                if "luid_" in instance:
                    parts = instance.split('_')
                    # Find 'luid' index
                    try:
                        idx = parts.index('luid')
                        # luid_0xHigh_0xLow
                        luid_str = f"{parts[idx+1]}_{parts[idx+2]}" 
                        
                        # Extract PID if present
                        # pid_XXXX_...
                        pid = None
                        if parts[0] == "pid":
                            pid = parts[1]
                        
                        if luid_str not in self.counters:
                            self.counters[luid_str] = []
                            self.luid_pids[luid_str] = set()
                        
                        if pid:
                            self.luid_pids[luid_str].add(pid)
                        
                        # Add counter
                        path = win32pdh.MakeCounterPath( (None, obj_name, instance, None, -1, "Utilization Percentage") )
                        h = win32pdh.AddCounter(self.query, path)
                        self.counters[luid_str].append(h)
                    except ValueError:
                        pass
        except Exception as e:
            logger.error(f"PDH Counter Refresh Error: {e}")

    def collect(self):
        if not self.initialized:
            self.initialize()
            if not self.initialized: return []

        results = []
        try:
            win32pdh.CollectQueryData(self.query)
            
            for luid, handles in self.counters.items():
                total_util = 0.0
                
                # Sum utilization of all engines
                # Logic: Task Manager treats graph as "Max(Engine Group)".
                # But summing simple engines (3D + Copy) often works for rough estimate.
                # Let's sum all.
                for h in handles:
                    try:
                        type, val = win32pdh.GetFormattedCounterValue(h, win32pdh.PDH_FMT_DOUBLE)
                        total_util += val
                    except: pass
                
                # Cap at 100? If parallel engines run, it can be > 100?
                # User cares about "How busy is it". 100% is full load.
                # Let's clamp at 100 for sanity in UI.
                if total_util > 100.0: total_util = 100.0
                
                # Logic to name the GPU
                name = self.luid_names.get(luid.upper(), None) # Try registry
                if not name:
                    if luid == self.primary_luid:
                        name = "Integrated GPU (System)"
                    else:
                        name = f"GPU {luid}"
                
                results.append({
                    "name": name,
                    "utilization_gpu": total_util,
                    "source": "PDH",
                    "id": luid
                })
        except Exception as e:
            logger.error(f"PDH Collect Error: {e}")
            # Re-init if query died?
        
        return results
