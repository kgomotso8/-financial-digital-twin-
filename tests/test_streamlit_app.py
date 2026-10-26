from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.brain.memory_store import EpisodicMemoryStore
from src.core.config import settings


def test_dashboard_opens_and_runs_after_login(monkeypatch):
    monkeypatch.setattr(settings, "DEFAULT_ADMIN_USER", "test-admin")
    monkeypatch.setattr(settings, "DEFAULT_ADMIN_PASS", "test-password")
    app_path = Path(__file__).resolve().parents[1] / "frontend" / "app.py"
    app = AppTest.from_file(str(app_path), default_timeout=90).run()

    app.text_input[0].set_value("test-admin")
    app.text_input[1].set_value("test-password")
    app.form_submit_button[0].click().run(timeout=90)

    try:
        assert not app.exception
        assert app.metric
        assert any("Cognitive Twin" in tab.label for tab in app.tabs)
    finally:
        twin_id = app.session_state.get("twin_id")
        if twin_id:
            EpisodicMemoryStore().delete_memory(twin_id)
