import psutil
import asyncio
import logging
import json
import  pythoncom
import  ctypes
import time
from backend.database import MonitorRepository
from backend.pdh_utils import PdhGpuCollector

logger = logging.getLogger(__name__)

# Try importing NVML and WMI
try:
    import pynvml
    HAS_NVML = True
except ImportError:
    HAS_NVML = False

try:
    import wmi
    HAS_WMI = True
except ImportError:
    HAS_WMI = False

# Windows Idle Time Structures
class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [
        ('cbSize', ctypes.c_uint),
        ('dwTime', ctypes.c_uint),
    ]

def get_idle_duration():
    try:
        lastInputInfo = LASTINPUTINFO()
        lastInputInfo.cbSize = ctypes.sizeof(lastInputInfo)
        if ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lastInputInfo)):
            millis = ctypes.windll.kernel32.GetTickCount() - lastInputInfo.dwTime
            return millis / 1000.0
    except Exception as e:
        logger.error(f"Idle time error: {e}")
    return 0.0

class SystemCollector:
    def __init__(self, repository: MonitorRepository):
        self.repository = repository
        self.running = False
        self._init_nvml()
        self._wmi_interface = None
        self.last_access_time = 0.0
        self.pdh_collector = PdhGpuCollector() # Init PDH
        
        # Optimization: Cache for expensive calls
        self.last_proc_scan = 0.0
        self.cached_procs = {"top_cpu": [], "top_memory": []}
        
        self.last_gpu_scan = 0.0
        self.cached_gpus = []
        
        # Split-Path Caching
        self.cached_heavy_metrics = {
            "top_processes": json.dumps({"top_cpu": [], "top_memory": []}),
            "gpu_stats": json.dumps([]),
            "user_idle_seconds": 0,
            "fan_speeds": json.dumps({})
        }
        self.last_heavy_scan = 0.0

    def register_access(self):
        """Called when the frontend hits an API endpoint"""
        self.last_access_time = time.time()

    def is_active(self):
        """Returns True if frontend was active recently (e.g. last 10 seconds)"""
        return (time.time() - self.last_access_time) < 15.0

    def _init_nvml(self):
        global HAS_NVML
        if HAS_NVML:
            try:
                pynvml.nvmlInit()
                logger.info("NVML Initialized successfully.")
            except pynvml.NVMLError as e:
                logger.warning(f"NVML Initialization failed: {e}")
                HAS_NVML = False

    def _get_wmi(self):
        if HAS_WMI:
            try:
                pythoncom.CoInitialize()
                return wmi.WMI()
            except Exception as e:
                logger.error(f"WMI init error: {e}")
        return None

    def _get_gpu_metrics(self) -> list:
        # Optimization: Cache GPU stats for 2 seconds
        if time.time() - self.last_gpu_scan < 2.0:
            return self.cached_gpus
            
        gpus = []
        
        # 1. NVML
        if HAS_NVML:
            try:
                device_count = pynvml.nvmlDeviceGetCount()
                for i in range(device_count):
                    handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                    name = pynvml.nvmlDeviceGetName(handle)
                    if isinstance(name, bytes):
                        name = name.decode("utf-8")
                    
                    try:
                        util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                        gpu_util = util.gpu
                        mem_util = util.memory
                    except: gpu_util = mem_util = 0

                    try:
                        mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                        mem_total = mem_info.total
                        mem_used = mem_info.used
                    except: mem_total = mem_used = 0

                    try:
                        temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
                    except: temp = 0

                    try:
                        power_mw = pynvml.nvmlDeviceGetPowerUsage(handle)
                        power_w = power_mw / 1000.0
                    except: power_w = 0

                    try:
                        limit_mw = pynvml.nvmlDeviceGetEnforcedPowerLimit(handle)
                        limit_w = limit_mw / 1000.0
                    except: limit_w = 0

                    clocks = {}
                    try:
                        clocks["graphics"] = pynvml.nvmlDeviceGetClockInfo(handle, pynvml.NVML_CLOCK_GRAPHICS)
                        clocks["memory"] = pynvml.nvmlDeviceGetClockInfo(handle, pynvml.NVML_CLOCK_MEM)
                        clocks["sm"] = pynvml.nvmlDeviceGetClockInfo(handle, pynvml.NVML_CLOCK_SM)
                    except: pass
                    
                    pcie = {}
                    try:
                        pcie["tx"] = pynvml.nvmlDeviceGetPcieThroughput(handle, pynvml.NVML_PCIE_UTIL_TX_BYTES) / 1000.0
                        pcie["rx"] = pynvml.nvmlDeviceGetPcieThroughput(handle, pynvml.NVML_PCIE_UTIL_RX_BYTES) / 1000.0
                    except: pass

                    gpus.append({
                        "id": i,
                        "source": "NVML",
                        "name": name,
                        "utilization_gpu": gpu_util,
                        "utilization_mem": mem_util,
                        "memory_total": mem_total,
                        "memory_used": mem_used,
                        "temperature": temp,
                        "power_watts": power_w,
                        "power_limit": limit_w,
                        "clocks": clocks,
                        "pcie": pcie
                    })
            except Exception as e:
                logger.error(f"NVML loop error: {e}")

        # 2. PDH Fallback / Supplement
        # We always run PDH to get Integrated Graphics (Intel)
        # We merge lists. If PDH finds same GPU as NVML, we prefer NVML for details but PDH for Util?
        # Actually, usually we rely on NVML for Nvidia.
        # We only add PDH entries if their name/LUID suggests they are NOT the Nvidia one.
        # Or simpler: Add ALL PDH stats as separate entries if they match "Intel"?
        # Let's grab them all, filtering logic next.
        pdh_gpus = self.pdh_collector.collect()
        
        # Merge Strategy:
        # If we have an NVML gpu "RTX 4050", and PDH finds "RTX 4050", we skip PDH.
        # If PDH finds "Intel Arc", we add it.
        # Matching by name is fuzzy.
        
        nvml_names = {g['name'].lower() for g in gpus}
        
        for p_gpu in pdh_gpus:
            # Check if name roughly matches an existing NVML one
            is_dup = False
            p_name_clean = p_gpu['name'].lower()
            if "nvidia" in p_name_clean:
                # Likely duplicate if we have any NVML gpus
                # But to be safe, check if any NVML name is substring or vice versa
                for n in nvml_names:
                    if n in p_name_clean or p_name_clean in n:
                        is_dup = True
                        break
            
            
            if not is_dup:
                # Filter out garbage "GPU 0x..." entries usually from software adapters
                if p_gpu['name'].startswith("GPU 0x"):
                    continue
                    
                # It's an Integrated GPU (Intel/AMD) or a secondary card not in NVML
                gpus.append({
                    "id": p_gpu['id'], 
                    "source": "PDH",
                    "name": p_gpu['name'],
                    "utilization_gpu": p_gpu['utilization_gpu'],
                    "memory_total": 0, # PDH doesn't give total easily here, or we need another counter
                    "memory_used": 0,
                    "temperature": 0,
                    "power_watts": 0,
                    "clocks": {},
                    "pcie": {}
                })

        # 3. WMI Fallback (Only if list still empty?)
        # PDH covers utilization, so WMI logic is mostly redundant for util,
        # but might provide static info like Total RAM if we wanted to map it.
        # For now, if we have PDH, we trust it for the "Missing Stats" request.
        
        self.cached_gpus = gpus
        self.last_gpu_scan = time.time()
        
        return gpus

    def _get_system_metrics(self) -> dict:
        try:
            ctx = psutil.cpu_stats()
            return {
                "ctx_switches": ctx.ctx_switches,
                "interrupts": ctx.interrupts,
                "syscalls": ctx.syscalls,
                "process_count": len(psutil.pids()),
            }
        except: return {}

    def _get_top_processes(self) -> dict:
        # Optimization: Only scan every 5 seconds, even in active mode
        if time.time() - self.last_proc_scan < 5.0:
            return self.cached_procs

        procs = []
        for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
            try:
                # cpu_percent can be 0.0 on first call, but useful for persistent apps
                # memory_info().rss is resident size
                procs.append({
                    "pid": p.info['pid'],
                    "name": p.info['name'],
                    "cpu_percent": p.info['cpu_percent'],
                    "memory_bytes": p.info['memory_info'].rss
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass
        
        # Sort by CPU
        top_cpu = sorted(procs, key=lambda x: x['cpu_percent'], reverse=True)[:5]
        # Sort by RAM
        top_mem = sorted(procs, key=lambda x: x['memory_bytes'], reverse=True)[:5]
        
        self.cached_procs = {
            "top_cpu": top_cpu,
            "top_memory": top_mem
        }
        self.last_proc_scan = time.time()
        
        return self.cached_procs

    async def _collect_heavy_metrics(self):
        """Collects expensive metrics: GPU, Processes, Idle Time. Run every few seconds."""
        try:
            # GPU
            gpu_stats = self._get_gpu_metrics()
            
            # Idle Time
            idle_seconds = get_idle_duration()
            
            # Top Processes
            # We bypass the internal cache logic of _get_top_processes because the Loop controls frequency now
            # But we can reuse the function if we strip the cache check inside it? 
            # Actually, let's just assume _get_top_processes is the logic.
            # But wait, we modified _get_top_processes to check time < 5.0. 
            # We should probably remove the internal time check there if we control it externally.
            # For now, calling it is safe.
            top_processes = self._get_top_processes()
            
            # Fans
            fans = {}
            if hasattr(psutil, "sensors_fans"):
                try: fans = psutil.sensors_fans()
                except: pass
            
            self.cached_heavy_metrics = {
                "top_processes": json.dumps(top_processes),
                "gpu_stats": json.dumps(gpu_stats),
                "user_idle_seconds": idle_seconds,
                "fan_speeds": json.dumps({k: [f.current for f in v] for k,v in fans.items()})
            }
            self.last_heavy_scan = time.time()
        except Exception as e:
            logger.error(f"Heavy collection error: {e}")

    def get_metrics(self) -> dict:
        """Collects FAST metrics only"""
        try:
            # --- Fast Metrics (Every 0.3s) ---
            # CPU
            cpu_pct = psutil.cpu_percent(interval=None) 
            cpu_freq = psutil.cpu_freq()
            cpu_freq_current = cpu_freq.current if cpu_freq else 0
            
            # RAM
            ram = psutil.virtual_memory()
            
            # CPU Temp
            cpu_temp = 0
            if hasattr(psutil, "sensors_temperatures"):
                try:
                    temps = psutil.sensors_temperatures()
                    for name, entries in temps.items():
                        if "cpu" in name.lower():
                            cpu_temp = entries[0].current if entries else 0
                            break
                except: pass

            # --- Frontend / Active Only (Expensive or Visual Only) ---
            disk_io_data = {}
            net_io_data = {}
            system_stats = {}
            disk_usage_percent = 0
            disk_read_bytes = 0
            disk_write_bytes = 0
            battery_percent = 0
            battery_plugged = False
            
            # Always collect basic disk/net/battery for "Fast" path if active
            full_mode = self.is_active()
            
            if full_mode:
                # Disk
                disk_io = psutil.disk_io_counters(perdisk=True)
                disk_io_data = {
                    k: {"read": v.read_bytes, "write": v.write_bytes} 
                    for k, v in disk_io.items()
                } if disk_io else {}
                
                disk_usage = psutil.disk_usage('/')
                disk_usage_percent = disk_usage.percent
                
                # Net
                net_io = psutil.net_io_counters(pernic=True)
                net_io_data = {
                    k: {"sent": v.bytes_sent, "recv": v.bytes_recv}
                    for k, v in net_io.items()
                } if net_io else {}

                # System
                system_stats = self._get_system_metrics()
                
                # Battery
                battery = psutil.sensors_battery()
                battery_percent = battery.percent if battery else 0
                battery_plugged = battery.power_plugged if battery else False
                
                # Legacy Aggregates
                if disk_io:
                    disk_read_bytes = sum(v.read_bytes for v in disk_io.values())
                    disk_write_bytes = sum(v.write_bytes for v in disk_io.values())

            data = {
                "cpu_percent": cpu_pct,
                "cpu_freq_current": cpu_freq_current,
                "ram_total": ram.total,
                "ram_available": ram.available,
                "ram_percent": ram.percent,
                "disk_read_bytes": disk_read_bytes,
                "disk_write_bytes": disk_write_bytes,
                "disk_percent": disk_usage_percent,
                "disk_io": json.dumps(disk_io_data),
                "net_io": json.dumps(net_io_data),
                "cpu_temp": cpu_temp,
                "fan_speed": 0, # Legacy
                "system_stats": json.dumps(system_stats),
                "battery_percent": battery_percent,
                "battery_plugged": battery_plugged,
                
                # MERGE HEAVY METRICS
                **self.cached_heavy_metrics
            }
            
            return data
        except Exception as e:
            logger.error(f"Error collecting metrics: {e}", exc_info=True)
            return {}
        except Exception as e:
            logger.error(f"Error collecting metrics: {e}", exc_info=True)
            return {}

    async def start_collection_loop(self):
        self.running = True
        logger.info("Starting collection loop...")
        
        last_collection = 0.0
        
        while self.running:
            # 1. Determine Target Interval
            # If active (frontend connected), fast updates (0.3s).
            # If background, slow updates (30s) for history/ML.
            is_active = self.is_active()
            target_interval = 0.3 if is_active else 30.0
            
            now = time.time()
            if now - last_collection >= target_interval:
                try:
                    # HEAVY UPDATE (Every 3s if active, or every cycle if passive)
                    # If passive (30s), we ALWAYs update heavy.
                    # If active (0.3s), we update heavy if 3s passed.
                    if (not is_active) or (now - self.last_heavy_scan >= 3.0):
                         # Run heavy collection in thread? 
                         # Ideally yes, but psutil calls are often thread-safe/GIL-releasing.
                         # Let's run it. "await" creates a point where other things can run.
                         await asyncio.to_thread(lambda: asyncio.run(self._collect_heavy_metrics())) 
                         # Wait, _collect_heavy_metrics is async? 
                         # Actually, the internal calls are sync. So we should define it as sync or wrap it.
                         # Since I defined it as async above, I can just await it?
                         # BUT, if I await it, I block the loop for ~2s.
                         # Blocking the loop blocks `save_metrics` for next fast cycle?
                         # NO. We want "Fire and Forget" for heavy metrics?
                         # Or just accept that every 3s we have a 1s lag?
                         # For now: await it. A 1s lag every 3s is better than constant 2s lag.
                         # Actually, wait. I defined _collect_heavy_metrics as `async`.
                         # But inside it calls sync methods. So it blocks the loop.
                         # Better: Run it in a thread.
                         await asyncio.to_thread(self.run_heavy_sync)
                         # pass
                    
                    # FAST UPDATE (Always)
                    metrics = await asyncio.to_thread(self.get_metrics)
                    if metrics:
                        await self.repository.save_metrics(metrics)
                    
                    last_collection = time.time()
                except Exception as e:
                    logger.error(f"Collection loop error: {e}")
            
            # 2. Check for functionality updates frequently
            await asyncio.sleep(0.1)

    def run_heavy_sync(self):
        """Sync wrapper for heavy metrics"""
        # Since _collect_heavy_metrics is async defined but uses sync calls...
        # Let's just redefine _collect_heavy_metrics as sync in next step?
        # Or just run the body here.
        try:
             # Just call the logic directly here for simplicity
            try:
                gpu_stats = self._get_gpu_metrics()
            except: gpu_stats = []
            
            try:
                idle_seconds = get_idle_duration()
            except: idle_seconds = 0
            
            try:
                top_processes = self._get_top_processes()
            except: top_processes = {}
            
            fans = {}
            if hasattr(psutil, "sensors_fans"):
                try: fans = psutil.sensors_fans()
                except: pass
            
            self.cached_heavy_metrics = {
                "top_processes": json.dumps(top_processes),
                "gpu_stats": json.dumps(gpu_stats),
                "user_idle_seconds": idle_seconds,
                "fan_speeds": json.dumps({k: [f.current for f in v] for k,v in fans.items()})
            }
            self.last_heavy_scan = time.time()
        except Exception as e:
            logger.error(f"Heavy sync error: {e}")

    def stop(self):
        self.running = False
        if HAS_NVML:
            try: pynvml.nvmlShutdown()
            except: pass
