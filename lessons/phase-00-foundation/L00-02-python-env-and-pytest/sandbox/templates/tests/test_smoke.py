from retail360 import __version__, hello


def test_version_string() -> None:
    assert isinstance(__version__, str)
    assert __version__.count(".") == 2


def test_hello_returns_branded_message() -> None:
    assert "Retail 360" in hello()
    assert __version__ in hello()
