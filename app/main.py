from fastapi import FastAPI
from app.api.routes.leads import router as leads_router
from app.api.routes.qualify import router as qualify_router
from datetime import datetime, timezone
from app.api.routes.tasks import router as tasks_router
from app.api.routes.qualify_chat import router as qualify_chat_router

app = FastAPI(title="AgentFlow")

app.include_router(leads_router)
app.include_router(qualify_router)
app.include_router(tasks_router)
app.include_router(qualify_chat_router)

@app.get("/health")
def health():
    return {
        "ok": True,
        "service": "agentflow",
        "time_utc": datetime.now(timezone.utc).isoformat()
    }
