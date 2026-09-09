from __future__ import annotations


def markdown_table(headers: list[str], rows: list[list[object]]) -> str:
    def safe(value: object) -> str:
        return str(value).replace("|", "\\|").replace("\n", " ")

    header = "| " + " | ".join(safe(item) for item in headers) + " |"
    separator = "| " + " | ".join("---" for _ in headers) + " |"
    body = ["| " + " | ".join(safe(item) for item in row) + " |" for row in rows]
    return "\n".join([header, separator, *body])
