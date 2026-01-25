import aiosqlite
import os
from pathlib import Path

DB_PATH = Path("data/monitor.db")
SCHEMA_PATH = Path("shared/schema.sql")

class MonitorRepository:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path

    async def init_db(self):
        # Ensure data directory exists
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        async with aiosqlite.connect(self.db_path) as db:
            # Enable Write-Ahead Logging for concurrency
            await db.execute("PRAGMA journal_mode=WAL;")
            
            with open(SCHEMA_PATH, "r") as f:
                schema = f.read()
            await db.executescript(schema)
            await db.commit()

    async def save_metrics(self, metrics: dict):
        sql = """
            INSERT INTO metrics (
                cpu_percent, cpu_freq_current, 
                ram_total, ram_available, ram_percent,
                disk_read_bytes, disk_write_bytes, disk_percent, disk_io,
                net_io,
                cpu_temp, fan_speed, fan_speeds,
                gpu_stats, system_stats,
                top_processes, user_idle_seconds,
                battery_percent, battery_plugged
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            metrics.get("cpu_percent"),
            metrics.get("cpu_freq_current"),
            metrics.get("ram_total"),
            metrics.get("ram_available"),
            metrics.get("ram_percent"),
            metrics.get("disk_read_bytes"),
            metrics.get("disk_write_bytes"),
            metrics.get("disk_percent"),
            metrics.get("disk_io"), # JSON
            metrics.get("net_io"), # JSON
            metrics.get("cpu_temp"),
            metrics.get("fan_speed"),
            metrics.get("fan_speeds"), # JSON
            metrics.get("gpu_stats"), # JSON
            metrics.get("system_stats"), # JSON
            metrics.get("top_processes"), # JSON
            metrics.get("user_idle_seconds"),
            metrics.get("battery_percent"),
            metrics.get("battery_plugged")
        )
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(sql, params)
            await db.commit()

    async def get_latest(self):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM metrics ORDER BY timestamp DESC LIMIT 1")
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def get_history(self, limit: int = 100):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("SELECT * FROM metrics ORDER BY timestamp DESC LIMIT ?", (limit,))
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def cleanup_old_data(self, days_to_keep: int = 7):
        """Deletes metrics older than the specified number of days."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "DELETE FROM metrics WHERE timestamp < datetime('now', ? || ' days')", 
                (f"-{days_to_keep}",)
            )
            await db.commit()
            # Optional: VACUUM to reclaim space, but might be heavy on startup
            # await db.execute("VACUUM") 

