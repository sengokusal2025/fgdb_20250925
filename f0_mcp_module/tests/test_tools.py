import os
import types

import pytest

from f0 import lib as f0lib
from f0_mcp import server_mcp as srv


def test_generate_randoms_default(tmp_path):
    out = tmp_path / "data"
    msg = srv.tool_generate_randoms(output_folder=str(out))
    assert "Saved CSV" in msg
    csv_path = out / "data.csv"
    assert csv_path.exists()
    nums = f0lib.load_numbers_csv(str(csv_path))
    assert len(nums) == f0lib.DEFAULT_COUNT


def test_generate_randoms_n(tmp_path):
    out = tmp_path / "data"
    msg = srv.tool_generate_randoms(n=7, output_folder=str(out))
    assert "count=7" in msg
    nums = f0lib.load_numbers_csv(str(out / "data.csv"))
    assert len(nums) == 7


def test_read_and_print(tmp_path):
    out = tmp_path / "data"
    # prepare
    csv_path = f0lib.save_numbers_csv([1, 2, 3], str(out))
    # read
    r = srv.tool_read_data(path=csv_path)
    p = srv.tool_print_data(path=csv_path)
    assert r == [1, 2, 3]
    assert p == [1, 2, 3]


def test_get_abstract_expression():
    assert srv.tool_get_abstract_expression() == "y=f0()"

