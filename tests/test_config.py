"""Settings parsing tests."""

from app.core.config import Settings


def test_sync_database_url():
    settings = Settings(database_url="mysql+asyncmy://app:app@db:3306/app")
    assert settings.sync_database_url == "mysql+pymysql://app:app@db:3306/app"


def test_cors_origins_csv_and_json():
    csv_settings = Settings(cors_origins="http://a.test, http://b.test")
    assert csv_settings.cors_origins == ["http://a.test", "http://b.test"]

    json_settings = Settings(cors_origins='["http://c.test"]')
    assert json_settings.cors_origins == ["http://c.test"]


def test_is_dev_and_list_cors():
    assert Settings(app_env="local").is_dev is True
    assert Settings(app_env="production").is_dev is False
    assert Settings(cors_origins=["http://only.test"]).cors_origins == ["http://only.test"]
