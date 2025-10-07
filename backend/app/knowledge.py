from __future__ import annotations

import textwrap
from typing import Any

import requests

from .config import AppConfig
from .oracle_client import OracleClient

FALLBACK_MESSAGE = (
    "Lo siento, solo puedo responder preguntas basadas en la informacion de la tabla "
    "autorizada. Por favor formula tu consulta en ese contexto."
)


class KnowledgeAgent:
    def __init__(self, oracle_client: OracleClient, config: AppConfig) -> None:
        self._oracle = oracle_client
        self._config = config

    def generate_response(
        self, message: str, history: list[dict[str, str]] | None = None
    ) -> dict[str, Any]:
        history = history or []
        rows = self._oracle.fetch_knowledge(
            search_terms=message,
            limit=self._config.max_rows,
        )
        if not rows:
            return {"answer": FALLBACK_MESSAGE, "source_chunks": []}

        context = self._format_context(rows)
        prompt = self._build_prompt(message, history, context)
        model_answer = self._call_model(prompt)

        if not model_answer.strip():
            return {"answer": FALLBACK_MESSAGE, "source_chunks": rows}

        return {"answer": model_answer.strip(), "source_chunks": rows}

    def _format_context(self, rows: list[dict[str, Any]]) -> str:
        chunks = []
        for idx, row in enumerate(rows, start=1):
            title = row.get("title")
            header = f"Fragmento {idx}"
            if title:
                header += f": {title}"
            body = row["content"]
            chunks.append(f"{header}\n{body}")
        return "\n\n".join(chunks)

    def _build_prompt(
        self,
        message: str,
        history: list[dict[str, str]],
        context: str,
    ) -> str:
        conversation = "\n".join(
            f"{turn['role'].capitalize()}: {turn['content']}"
            for turn in history[-5:]
        )
        instructions = textwrap.dedent(
            """
            Eres un analista de datos especializado en aseguramiento de ingresos para una
            empresa de telecomunicaciones. Solo puedes responder utilizando la informacion
            que aparece en los fragmentos de la base de conocimiento. Si la pregunta no se
            puede responder con esa informacion, responde exactamente:
            "Lo siento, solo puedo responder preguntas basadas en la informacion de la tabla autorizada."
            """
        ).strip()

        return textwrap.dedent(
            f"""
            {instructions}

            Historial:
            {conversation if conversation else 'N/A'}

            Fragmentos disponibles:
            {context}

            Pregunta del usuario:
            {message}

            Analiza los fragmentos y responde de forma concisa y directa en tono profesional.
            """
        ).strip()

    def _call_model(self, prompt: str) -> str:
        payload = {
            "model": self._config.model.model,
            "temperature": self._config.model.temperature,
            "max_tokens": self._config.model.max_tokens,
            "messages": [
                {"role": "system", "content": "Eres un analista de datos de aseguramiento de ingresos."},
                {"role": "user", "content": prompt},
            ],
        }

        response = requests.post(
            f"{self._config.model.base_url}/chat/completions",
            json=payload,
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()

        choices = data.get("choices", [])
        if not choices:
            return ""

        return choices[0]["message"]["content"]
