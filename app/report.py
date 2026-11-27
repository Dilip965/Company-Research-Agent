from pathlib import Path


def save_report(company: str, content: str) -> Path:
    output_dir = Path("data")
    output_dir.mkdir(exist_ok=True)
    safe_name = "".join(c.lower() if c.isalnum() else "-" for c in company).strip("-")
    path = output_dir / f"{safe_name}-research.md"
    path.write_text(content, encoding="utf-8")
    return path
