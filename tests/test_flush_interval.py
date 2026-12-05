from app.config import Config


def test_low_db_queue_is_saved_at_least_every_minute():
    # Visitor counts sit in memory until flushed; a server restart loses what is still queued.
    # One minute keeps that loss small (it was five minutes).
    assert Config.LOW_DB_FLUSH_SECONDS <= 60
