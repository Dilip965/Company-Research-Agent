import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.web import app


class ResearchWebTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_home_serves_research_form(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Generate report", response.text)

    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"})
    @patch("app.web.run_research", return_value="Cited report")
    def test_research_returns_report(self, run_research):
        response = self.client.post("/api/research", json={"company": "  Example  "})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"company": "Example", "report": "Cited report"})
        run_research.assert_called_once_with("Example")

    @patch("app.web.run_research")
    def test_research_rejects_blank_company(self, run_research):
        response = self.client.post("/api/research", json={"company": "  "})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Enter a company name.")
        run_research.assert_not_called()

    @patch.dict(os.environ, {"OPENAI_API_KEY": ""})
    @patch("app.web.run_research")
    def test_research_reports_missing_key(self, run_research):
        response = self.client.post("/api/research", json={"company": "Example"})
        self.assertEqual(response.status_code, 503)
        self.assertIn("OPENAI_API_KEY", response.json()["detail"])
        run_research.assert_not_called()

    @patch.dict(os.environ, {"OPENAI_API_KEY": "test-key"})
    @patch("app.web.run_research", side_effect=RuntimeError("No web search results"))
    def test_research_surfaces_failure(self, run_research):
        with self.assertLogs("app.web", level="ERROR"):
            response = self.client.post("/api/research", json={"company": "Example"})
        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.json()["detail"], "No web search results")


if __name__ == "__main__":
    unittest.main()
