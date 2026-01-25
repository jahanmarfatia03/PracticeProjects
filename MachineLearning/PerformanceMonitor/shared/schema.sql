CREATE TABLE IF NOT EXISTS metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    cpu_percent REAL,
    cpu_freq_current REAL,
    ram_total INTEGER,
    ram_available INTEGER,
    ram_percent REAL,
    disk_read_bytes INTEGER,
    disk_write_bytes INTEGER,
    disk_percent REAL,
    disk_io TEXT,
    net_io TEXT,
    fan_speed INTEGER, 
    fan_speeds TEXT,
    gpu_stats TEXT,
    system_stats TEXT,
    top_processes TEXT,
    user_idle_seconds REAL,
    cpu_temp REAL,
    battery_percent REAL,
    battery_plugged BOOLEAN
);

CREATE TABLE IF NOT EXISTS network_baselines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hour_of_day INTEGER,
    day_of_week INTEGER,
    avg_sent_bytes REAL,
    avg_recv_bytes REAL,
    std_dev_sent REAL,
    std_dev_recv REAL,
    sample_count INTEGER DEFAULT 0,
    UNIQUE(hour_of_day, day_of_week)
);
