from __future__ import annotations

import logging

import cx_Oracle
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import load_config
from .knowledge import KnowledgeAgent, FALLBACK_MESSAGE
from .oracle_client import OracleClient
from .schemas import ChatRequest, ChatResponse, SourceChunk

logger = logging.getLogger("revenue-assurance-agent")
logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Revenue Assurance AI Agent", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

config = load_config()
oracle_client = OracleClient(config.oracle)
agent = KnowledgeAgent(oracle_client, config)


@app.post("/api/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest) -> ChatResponse:
    try:
        result = agent.generate_response(request.message, request.history)
    except cx_Oracle.DatabaseError as exc:  # pragma: no cover
        logger.exception("Oracle query failed")
        raise HTTPException(
            status_code=500,
            detail="Error al consultar la base de conocimiento.",
        ) from exc
    except Exception as exc:  # pragma: no cover
        logger.exception("Unexpected error while generating response")
        raise HTTPException(
            status_code=500,
            detail="No se pudo generar la respuesta.",
        ) from exc

    source_chunks = [
        SourceChunk(title=chunk.get("title"), content=chunk["content"])
        for chunk in result["source_chunks"]
    ]

    answer_text = result.get("answer", FALLBACK_MESSAGE)
    return ChatResponse(answer=answer_text, source_chunks=source_chunks)


@app.get("/healthz")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


if __name__ == "__main__":  # pragma: no cover - manual startup helper
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=config.api_host,
        port=config.api_port,
        reload=True,
    )
