from fastapi import FastAPI
from pydantic import BaseModel
from payload_engine.api.analysis import analyze_scan
from payload_engine.api.inference import recommend
from payload_engine.api.scan_live import run_live_scan

app = FastAPI(
    title="Smart Security Payload API",
    version="1.0"
)


class RecommendationRequest(BaseModel):
    query: str
    top_k: int = 5


class LiveScanRequest(BaseModel):
    project_name: str
    target_url: str


@app.get("/")
def root():
    return {
        "status": "running",
        "service": "Smart Security Payload API"
    }


@app.post("/recommend")
def recommend_endpoint(req: RecommendationRequest):
    return recommend(
        req.query,
        top_k=req.top_k
    )


@app.post("/scan/live")
def live_scan(req: LiveScanRequest):

    result = run_live_scan(
    req.project_name,
    req.target_url
)

    analysis = analyze_scan(
        result["scan_json"]
)

    return {

        "status": "completed",

        "alerts_found": len(analysis),

        "results": analysis

}
