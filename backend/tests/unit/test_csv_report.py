"""Unit test cho báo cáo CSV (evaluation/reports/report_builder.py)."""

import csv
import io

import pytest

from evaluation.reports.report_builder import build_csv


def _exported(value):
    content = build_csv([], ["cột"], [{"cột": value}]).lstrip("\ufeff")
    return list(csv.reader(io.StringIO(content, newline="")))[-1][0]


@pytest.mark.parametrize("text", ["=HYPERLINK(\"https://evil.example\")", "+1+cmd", "-2+3", "@SUM(A1)", "  =1+1", "\t=1+1", "\r=1+1"])
def test_untrusted_text_is_not_exported_as_a_formula(text):
    assert _exported(text) == f"'{text}"


@pytest.mark.parametrize(
    "value, expected",
    [(-0.5, "-0.5000"), (-3, "-3"), ("-0.25", "-0.25"), (True, "true"), (None, ""), ("Trả lời: a = b [1]", "Trả lời: a = b [1]")],
)
def test_numbers_and_ordinary_text_are_unchanged(value, expected):
    assert _exported(value) == expected


def test_metadata_values_are_neutralized_too():
    assert "'=1+1" in build_csv([("dataset", "=1+1")], [], [])
