from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterable

import cx_Oracle

from .config import OracleConfig


class OracleClient:
    def __init__(self, config: OracleConfig) -> None:
        self._config = config
        self._pool = cx_Oracle.SessionPool(
            user=config.user,
            password=config.password,
            dsn=config.dsn,
            min=1,
            max=4,
            increment=1,
            encoding=config.encoding,
            nencoding=config.nencoding,
            threaded=True,
        )

    @contextmanager
    def connection(self):
        connection = self._pool.acquire()
        try:
            yield connection
        finally:
            self._pool.release(connection)

    def fetch_knowledge(self, search_terms: str, limit: int) -> list[dict[str, Any]]:
        """Retrieve rows that loosely match the provided text."""
        pattern = f"%{search_terms.lower()}%"
        query = self._build_query(limit)

        with self.connection() as conn, conn.cursor() as cursor:
            cursor.execute(
                query,
                {
                    "pattern": pattern,
                },
            )
            rows = cursor.fetchmany(limit)

        results: list[dict[str, Any]] = []
        for row in rows:
            if self._config.title_column:
                title, content = row
            else:
                title, content = None, row[0]

            payload = {"content": content}
            if title:
                payload["title"] = title
            results.append(payload)
        return results

    def _build_query(self, limit: int) -> str:
        table = self._config.table_name
        content_column = self._config.content_column
        limit = max(1, min(limit, 500))

        if self._config.title_column:
            projection = f"{self._config.title_column}, {content_column}"
            ordering = f"ORDER BY CASE WHEN LOWER({self._config.title_column}) LIKE :pattern THEN 0 ELSE 1 END"
        else:
            projection = content_column
            ordering = ""

        return (
            f"SELECT {projection} FROM {table} "
            f"WHERE LOWER({content_column}) LIKE :pattern "
            f"{ordering} "
            f"FETCH FIRST {limit} ROWS ONLY"
        )
