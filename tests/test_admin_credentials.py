from src.core.config import get_admin_credentials, settings


def test_streamlit_secrets_take_precedence_over_environment(monkeypatch):
    monkeypatch.setattr(settings, "DEFAULT_ADMIN_USER", "local-admin")
    monkeypatch.setattr(settings, "DEFAULT_ADMIN_PASS", "local-password")

    assert get_admin_credentials(
        {"ADMIN_USER": "cloud-admin", "ADMIN_PASS": "cloud-password"}
    ) == ("cloud-admin", "cloud-password")


def test_admin_credentials_fall_back_to_environment(monkeypatch):
    monkeypatch.setattr(settings, "DEFAULT_ADMIN_USER", "local-admin")
    monkeypatch.setattr(settings, "DEFAULT_ADMIN_PASS", "local-password")

    assert get_admin_credentials() == ("local-admin", "local-password")
