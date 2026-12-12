"""Evaluation metrics: precision/recall/MRR and rejection behaviour."""

import pytest

from eval.ads_eval import (
    DEFAULT_CASES,
    EvalCase,
    evaluate,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)


def test_precision_and_recall_at_k():
    retrieved = ["a", "b", "c"]
    relevant = {"a", "c", "d"}
    assert precision_at_k(retrieved, relevant, 2) == 0.5
    assert recall_at_k(retrieved, relevant, 3) == pytest.approx(
        2 / 3
    )
    assert recall_at_k(retrieved, relevant, 1) == pytest.approx(
        1 / 3
    )


def test_reciprocal_rank():
    assert reciprocal_rank(["x", "a"], {"a"}) == 0.5
    assert reciprocal_rank(["a"], {"a"}) == 1.0
    assert reciprocal_rank(["x"], {"a"}) == 0.0


async def test_evaluation_on_labelled_catalogue(catalogue):
    cases = [
        EvalCase(
            name="camera",
            query=(
                "I am planning a trip to Italy and need a "
                "travel camera."
            ),
            relevant={"Voyager Travel Camera"},
        ),
        EvalCase(
            name="sofa",
            query=(
                "I need a modern sofa for a minimalist "
                "living room."
            ),
            relevant={"Halden Modular Sofa"},
        ),
        EvalCase(
            name="irrelevant",
            query="How do I reverse a linked list?",
            relevant=set(),
            expect_no_ads=True,
        ),
    ]
    report = await evaluate(cases, k=3)
    data = report.as_dict()

    assert data["precision_at_k"] > 0.5
    assert data["recall_at_k"] > 0.5
    assert data["mrr"] > 0.5
    assert data["irrelevant_rejection_rate"] == 1.0
    assert data["latency_ms"] < 2000
    assert data["ctr"] is None
    assert "not available" in data["ctr_note"]


async def test_default_cases_are_defined():
    names = {case.name for case in DEFAULT_CASES}
    assert "travel_camera" in names
    assert "irrelevant_programming" in names
