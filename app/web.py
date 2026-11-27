import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from openai import AuthenticationError, OpenAIError, RateLimitError
from pydantic import BaseModel, Field

from app.agent import run_research

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")
logger = logging.getLogger(__name__)
app = FastAPI(title="AI Research Agent")


class ResearchRequest(BaseModel):
    company: str = Field(max_length=200)


@app.get("/", response_class=FileResponse)
def home() -> FileResponse:
    return FileResponse(PROJECT_ROOT / "app" / "static" / "index.html")


@app.post("/api/research")
def research(request: ResearchRequest) -> dict[str, str]:
    company = request.company.strip()
    if not company:
        raise HTTPException(status_code=400, detail="Enter a company name.")
    if not os.getenv("OPENAI_API_KEY", "").strip():
        raise HTTPException(
            status_code=503,
            detail="Set OPENAI_API_KEY in the project's .env file, then restart the server.",
        )

    try:
        report = run_research(company)
    except AuthenticationError:
        logger.exception("OpenAI authentication failed")
        raise HTTPException(
            status_code=502, detail="OpenAI rejected the API key. Check your .env file."
        )
    except RateLimitError:
        logger.exception("OpenAI rate limit or quota exceeded")
        raise HTTPException(
            status_code=502,
            detail="OpenAI rate limit or quota exceeded. Check your account and try again.",
        )
    except OpenAIError:
        logger.exception("OpenAI request failed")
        raise HTTPException(
            status_code=502, detail="The OpenAI request failed. Check the server logs."
        )
    except RuntimeError as error:
        logger.exception("Research failed")
        raise HTTPException(status_code=502, detail=str(error))
    except Exception:
        logger.exception("Unexpected research failure")
        raise HTTPException(
            status_code=500, detail="Research failed. Check the server logs for details."
        )

    return {"company": company, "report": report}
