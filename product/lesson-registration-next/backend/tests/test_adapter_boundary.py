import app.adapters


def test_adapter_namespace_importable():
    assert app.adapters.__name__ == "app.adapters"
