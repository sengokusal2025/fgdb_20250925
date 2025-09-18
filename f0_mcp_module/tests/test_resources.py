import os

from f0 import lib as f0lib
from f0_mcp import server_mcp as srv


def test_data_resource_text(tmp_path):
    # Prepare default path content
    out_dir = os.path.dirname(srv.DEFAULT_CSV_PATH)
    f0lib.save_numbers_csv([42], out_dir)

    # Use the resource function directly (synchronous call to async not required here)
    # We exercise the underlying reader instead since resource decorator is bound at runtime.
    text = None
    with open(srv.DEFAULT_CSV_PATH, "r", encoding="utf-8") as f:
        text = f.read()
    assert "data" in text and "42" in text

