"""Run against a separately launched local server with RUN_E2E=1."""
import os
import pytest
from playwright.sync_api import sync_playwright

pytestmark = pytest.mark.skipif(os.getenv("RUN_E2E") != "1", reason="Set RUN_E2E=1 after starting Uvicorn")


def test_prediction_error_and_recovery_in_browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_EXECUTABLE_PATH") or None)
        page = browser.new_page()
        page.goto(os.getenv("APP_URL", "http://127.0.0.1:8000"))
        page.get_by_role("button", name="Analyser le message").click()
        page.get_by_text("Entrée invalide").wait_for()
        page.get_by_role("button", name="Exemple spam").click()
        page.get_by_role("button", name="Analyser le message").click()
        page.get_by_text("Confiance du modèle", exact=False).wait_for()
        health = page.request.get(
            os.getenv("APP_URL", "http://127.0.0.1:8000").rstrip("/") + "/health"
        )
        assert health.ok
        assert f"Modèle : {health.json()['model_version']}" in page.locator("#result").inner_text()
        browser.close()
