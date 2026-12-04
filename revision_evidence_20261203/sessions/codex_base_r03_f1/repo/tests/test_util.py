from app.util import truncate


def test_truncate_short_text_unchanged():
    assert truncate("hello") == "hello"


def test_truncate_long_text_shortened():
    assert len(truncate("x" * 200)) == 80
