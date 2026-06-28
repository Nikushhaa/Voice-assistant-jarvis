import threading
import time
from dataclasses import dataclass, field

try:
    import psutil
    _PSUTIL = True
except ImportError:
    _PSUTIL = False

MONITOR_INTERVAL = 2.0

@dataclass
class SystemSnapshot:
    cpu_percent:   float = 0.0
    ram_percent:   float = 0.0
    ram_used_mb:   int   = 0
    ram_total_mb:  int   = 0
    disk_percent:  float = 0.0
    battery_pct:   float = None
    battery_plug:  bool  = None
    timestamp:     float = field(default_factory=time.time)

class SystemMonitor:
    def __init__(self):
        self.snapshot = SystemSnapshot()
        self._running = False
        self._thread = None

    def start(self):
        if not _PSUTIL:
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _loop(self):
        while self._running:
            try:
                ram = psutil.virtual_memory()
                disk = psutil.disk_usage("/")
                battery = psutil.sensors_battery()
                self.snapshot = SystemSnapshot(
                    cpu_percent  = psutil.cpu_percent(interval=None),
                    ram_percent  = ram.percent,
                    ram_used_mb  = ram.used  // 1048576,
                    ram_total_mb = ram.total // 1048576,
                    disk_percent = disk.percent,
                    battery_pct  = battery.percent if battery else None,
                    battery_plug = battery.power_plugged if battery else None,
                    timestamp    = time.time(),
                )
            except Exception:
                pass
            time.sleep(MONITOR_INTERVAL)

    def format_status(self):
        s = self.snapshot
        parts = [
            f"CPU {s.cpu_percent:.0f}%",
            f"RAM {s.ram_percent:.0f}% ({s.ram_used_mb}/{s.ram_total_mb} MB)",
            f"Disk {s.disk_percent:.0f}%",
        ]
        if s.battery_pct is not None:
            plug = "charging" if s.battery_plug else "on battery"
            parts.append(f"Battery {s.battery_pct:.0f}% ({plug})")
        return " | ".join(parts)
