# AI Research Agent

A company research agent that searches the web and uses OpenAI to produce a
source-cited research report.

## Requirements
- Python 3.10+
- An OpenAI API key and network access

## Setup

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Create a `.env` file and add your API key:

```env
OPENAI_API_KEY=your_api_key_here
```

Optionally set `OPENAI_MODEL` in `.env` to override the default `gpt-4o-mini`
model. Never commit your `.env` file or share your API key.

## Run the web interface

From the project directory, with the virtual environment activated:

```bash
python -m uvicorn app.web:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000, enter a company name, and select **Generate
report**. The report is also saved under `data/`. The interface is intended
for local use and has no login; do not expose it to the internet.

The company name is sent to OpenAI, whose web-search tool retrieves current
sources for the report. Check factual claims against the cited sources.
OpenAI model and web-search usage may incur charges. The selected model and
account must support the OpenAI Responses API and web search.

## Run the command-line agent

```bash
python -m app.main
```

Enter a company name when prompted. The agent searches the web, generates a
report with source URLs, prints it, and saves a copy under `data/`.
