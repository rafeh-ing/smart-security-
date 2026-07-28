from fastapi import FastAPI
from pydantic import BaseModel
from payload_engine.pipeline.analyze_pipeline import AnalyzePipeline
from payload_engine.services.scan_service import ScanService
from payload_engine.services.analysis_service import AnalysisService
from payload_engine.services.payload_service import PayloadService
from fastapi import UploadFile, File
import shutil
from pathlib import Path
from payload_engine.pipeline.live_scan_pipeline import LiveScanPipeline
app = FastAPI(
    title="Smart Security Platform API",
    version="2.0.0"
)


# --------------------------------------------------
# Request Models
# --------------------------------------------------

class RecommendationRequest(BaseModel):
    query: str
    top_k: int = 5


class LiveScanRequest(BaseModel):
    project_name: str
    target_url: str


# --------------------------------------------------
# Root
# --------------------------------------------------

@app.get("/")
def root():

    return {
        "status": "running",
        "version": "2.0",
        "service": "Smart Security Platform API"
    }


# --------------------------------------------------
# Payload Recommendation
# --------------------------------------------------

@app.post("/recommend")
def recommend(req: RecommendationRequest):

    return PayloadService.recommend(
        query=req.query,
        top_k=req.top_k,
    )


# --------------------------------------------------
# Live Scan
# --------------------------------------------------

@app.post("/scan/live")
def live_scan(req: LiveScanRequest):

    result = LiveScanPipeline.run(

        req.project_name,

        req.target_url

    )

    return {

        "status": "completed",

        "run": result["run"],

        "path": result["path"],

        "report": result["report"],

        "alerts": len(result["analysis"])

    }
@app.post("/scan/upload")
def upload_scan(file: UploadFile = File(...)):

    uploads = Path("uploads")

    uploads.mkdir(
        parents=True,
        exist_ok=True,
    )

    destination = uploads / file.filename

    with open(destination, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    results = AnalyzePipeline.run(destination)

    return {

        "status": "completed",

        "source": "uploaded_scan",

        "filename": file.filename,

        "alerts_found": len(results),

        "results": results

    }
