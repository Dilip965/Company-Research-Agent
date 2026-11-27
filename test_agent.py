import unittest
from io import BytesIO
from types import SimpleNamespace
from urllib.error import URLError
from unittest.mock import patch

from app import agent
from app.tools import SearchError, search_web


def response_with_citations(report="Actual findings", citations=None, status="completed"):
    if citations is None:
        citations = [SimpleNamespace(
            type="url_citation", title="Company profile", url="https://example.com/company"
        )]
    return SimpleNamespace(
        status=status,
        output_text=report,
        output=[
            SimpleNamespace(
                type="message",
                content=[SimpleNamespace(type="output_text", annotations=citations)],
            )
        ],
    )


class ResearchAgentTests(unittest.TestCase):
    @patch.dict("os.environ", {"OPENAI_MODEL": "gpt-4o-mini"})
    @patch("app.agent.save_report")
    @patch("app.agent.OpenAI")
    def test_run_research_requests_and_saves_cited_report(self, openai_class, save_report):
        create = openai_class.return_value.responses.create
        citation = SimpleNamespace(
            type="url_citation", title="Company profile", url="https://example.com/company"
        )
        create.return_value = response_with_citations(citations=[citation, citation])

        report = agent.run_research("  Example Company  ")

        self.assertIn("Actual findings", report)
        self.assertEqual(report.count("https://example.com/company"), 1)
        self.assertEqual(create.call_args.kwargs["model"], "gpt-4o-mini")
        self.assertEqual(create.call_args.kwargs["tool_choice"], "required")
        self.assertEqual(create.call_args.kwargs["tools"], [{"type": "web_search_preview"}])
        self.assertIn("Write a completed company research report for Example Company",
                      create.call_args.kwargs["input"])
        save_report.assert_called_once_with("Example Company", report)

    @patch("app.agent.OpenAI")
    def test_run_research_rejects_blank_company(self, openai_class):
        with self.assertRaisesRegex(ValueError, "Company name cannot be empty"):
            agent.run_research("  ")
        openai_class.assert_not_called()

    @patch("app.agent.save_report")
    @patch("app.agent.OpenAI")
    def test_rejects_report_without_web_citations(self, openai_class, save_report):
        openai_class.return_value.responses.create.return_value = response_with_citations(
            citations=[]
        )
        with self.assertRaisesRegex(RuntimeError, "did not include any web source citations"):
            agent.run_research("Example Company")
        save_report.assert_not_called()

    @patch("app.agent.save_report")
    @patch("app.agent.OpenAI")
    def test_rejects_incomplete_response(self, openai_class, save_report):
        openai_class.return_value.responses.create.return_value = response_with_citations(
            status="incomplete"
        )
        with self.assertRaisesRegex(RuntimeError, "did not complete"):
            agent.run_research("Example Company")
        save_report.assert_not_called()

    @patch("app.tools.urlopen")
    def test_search_web_returns_source_urls_and_snippets(self, urlopen):
        urlopen.return_value = BytesIO(
            b"<rss><channel>"
            b"<item><title>Company profile</title>"
            b"<link>https://example.com/company</link>"
            b"<description>Company profile snippet</description></item>"
            b"<item><title>No URL</title></item>"
            b"</channel></rss>"
        )
        self.assertEqual(
            search_web("Example Company"),
            [{
                "title": "Company profile",
                "url": "https://example.com/company",
                "snippet": "Company profile snippet",
            }],
        )

    @patch("app.tools.urlopen", side_effect=URLError("Connection failed"))
    def test_search_web_reports_network_errors(self, urlopen):
        with self.assertRaises(SearchError):
            search_web("Example Company")


if __name__ == "__main__":
    unittest.main()
