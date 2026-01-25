from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import asyncio
from backend.database import MonitorRepository
from .collector import SystemCollector, logger
from .logic.analysis import MetricAnalyzer
import logging
import os
import time

# Configure logging
logging.basicConfig(level=logging.INFO)

repository = MonitorRepository()
collector = SystemCollector(repository)
analyzer = MetricAnalyzer()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await repository.init_db()
    # Cleanup data older than 7 days to save space
    # Cleanup data older than 7 days to save space
    await repository.cleanup_old_data(days_to_keep=7)
    collection_task = asyncio.create_task(collector.start_collection_loop())
    yield
    # Shutdown
    collector.stop()
    await collection_task

app = FastAPI(title="Hardware Monitor API", lifespan=lifespan)

@app.get("/stats/latest")
async def get_latest_stats():
    collector.register_access()
    data = await repository.get_latest()
    if not data:
        raise HTTPException(status_code=404, detail="No data available yet")
    
    # Fetch recent history for analysis (e.g., last 50 points)
    history = await repository.get_history(limit=50)
    
    # Perform analysis
    analysis_result = analyzer.analyze(data, history)
    
    # Merge analysis results into the response
    response_data = dict(data)
    response_data["is_anomaly"] = analysis_result["is_anomaly"]
    response_data["anomalies"] = analysis_result["anomalies"]
    
    return response_data

@app.get("/stats/history")
async def get_history(limit: int = 100):
    data = await repository.get_history(limit)
    return data

# Serve React Frontend
# Mount assets
if os.path.exists("frontend/dist/assets"):
    app.mount("/assets", StaticFiles(directory="frontend/dist/assets"), name="assets")

# Serve index.html for root and other paths
@app.get("/")
async def serve_root():
    if os.path.exists("frontend/dist/index.html"):
        return FileResponse("frontend/dist/index.html")
    return {"message": "Frontend not built. Run 'npm run build' in frontend directory."}

@app.get("/{full_path:path}")
async def serve_react(full_path: str):
    # If API call falls through, it might hit here, but API routes defined above take precedence.
    # We should ensure we don't catch API calls if they don't match (already handled by precedence)
    # But if an API call IS invalid (404), it might hit this? 
    # Actually, catch-all paths match everything.
    # To be safe: checks boundaries.
    if full_path.startswith("stats") or full_path.startswith("api"):
        raise HTTPException(status_code=404, detail="Not Found")
    
    # Serve index.html
    if os.path.exists("frontend/dist/index.html"):
        return FileResponse("frontend/dist/index.html")
    return {"message": "Frontend not built. Run 'npm run build' in frontend directory."}

if __name__ == "__main__":
    import uvicorn
    # Use 0.0.0.0 for external access if needed, or 127.0.0.1 for local only
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
