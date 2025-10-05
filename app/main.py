from fastapi import FastAPI
from fastapi.responses import ORJSONResponse
from app.routers.classify import router as classify_router
from app.routers.answer import router as answer_router
from app.routers.chat import router as chat_turn_router
from app.routers.route import router as route_router
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="AI Orchestrator — Chat",
    version="0.1.0",
    default_response_class=ORJSONResponse
)

@app.get("/")
def home():
    return {
        "message": "Welcome to the AI Orchestrator Chat API!",
        "docs": "/docs",
        "health": "/healthz"
    }

app.include_router(classify_router)
app.include_router(answer_router)
app.include_router(chat_turn_router)
app.include_router(route_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)