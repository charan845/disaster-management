from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from dangerplot import generate_map
from risks_perlocation import analyze_country

User = get_user_model()


class RiskAnalysisTests(TestCase):
    def test_analyze_country_with_alias(self):
        summary, fig = analyze_country("us")
        self.assertIsNotNone(summary)
        self.assertIsNotNone(fig)
        self.assertFalse(summary.empty)

    def test_analyze_country_unknown_returns_none(self):
        summary, fig = analyze_country("NonExistentCountryXYZ")
        self.assertIsNone(summary)
        self.assertIsNone(fig)

    def test_generate_map_returns_html(self):
        chart_html = generate_map()
        self.assertIn("plotly", chart_html.lower())


class AuthAndViewsTests(TestCase):
    def setUp(self):
        self.email = "TestUser@Example.com"
        self.password = "StrongPass123!"
        self.user = User.objects.create_user(email=self.email.lower(), password=self.password)

    def test_case_insensitive_email_login(self):
        response = self.client.post(
            reverse("login"),
            {"email": "testuser@example.com", "password": self.password},
        )
        self.assertRedirects(response, reverse("dashboard"))

    def test_protected_views_require_login(self):
        for name in ("dashboard", "worldmap", "country", "explain_graph"):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302)
            self.assertIn(reverse("login"), response.url)

    def test_country_analysis_and_explain_graph_logged_in(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("country"), {"country": "India"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Disaster Frequency in India")

        explain_resp = self.client.post(
            reverse("explain_graph"),
            {"country": "India", "action": "analyze"},
        )
        self.assertEqual(explain_resp.status_code, 200)
        self.assertContains(explain_resp, "plotly")
