"""Regression tests for the bundled fonts, risk table and score card."""

import numpy as np
import pandas as pd
import pytest
from PIL import Image

from fasterrisk.binarization_util import BinBinarizer
from fasterrisk.score_visual import ScoreCardVisualizer, TableVisualizer, output_to_score_intervals
from fasterrisk.wrapper import FasterRisk


def test_score_intervals_keep_open_ends_and_offsets():
    # In pandas 3, filling a column in place through a Series has no effect.
    text = "1. rank<=2    -5 point(s) |\n2. age<=40    3 point(s) |"
    intervals, offsets = output_to_score_intervals(text, {"rank": 4, "age": 60})

    assert intervals["feature"].tolist() == ["age", "age", "rank", "rank"]
    assert intervals["interval_lower"].tolist() == [-np.inf, 40, -np.inf, 2]
    assert intervals["interval_upper"].tolist() == [40, np.inf, 2, np.inf]
    assert intervals["interval_points"].tolist() == [3, 0, 0, 5]
    assert offsets.set_index("feature")["interval_points"].to_dict() == {"age": 0, "rank": -5}


@pytest.mark.parametrize("as_array", [False, True])
def test_multifeature_card_matches_predictions(monkeypatch, as_array):
    # Two ordinary threshold columns, no missing indicators. The training
    # sample omits one combination that the classifier still scores.
    X = pd.DataFrame({"rank<=2": [1, 1, 0, 0], "age<=40": [1, 0, 1, 0]})
    model = FasterRisk(k=2)
    model.multipliers_ = np.array([2.0])
    model.beta0_ = np.array([1.0])
    model.betas_ = np.array([[-5.0, 3.0]])
    model.is_fitted_ = True
    draw_card = ScoreCardVisualizer.generate_visual_card
    draw_table = TableVisualizer.generate_table
    rendered = {}

    def capture_card(self, **kwargs):
        rendered["intervals"] = self.df.copy()
        return draw_card(self, **kwargs)

    def capture_table(self, title):
        rendered["risks"] = self.df_table.set_index("Score")["Risk"]
        return draw_table(self, title)

    monkeypatch.setattr(ScoreCardVisualizer, "generate_visual_card", capture_card)
    monkeypatch.setattr(TableVisualizer, "generate_table", capture_table)
    train = X.iloc[:3]
    model.visualize_risk_card(list(X.columns), train.to_numpy() if as_array else train)

    intervals = rendered["intervals"]
    assert intervals["feature"].tolist() == ["age", "age", "rank", "rank"]
    assert intervals["interval_upper"].tolist() == [40, np.inf, 2, np.inf]
    assert intervals["interval_points"].tolist() == [3, 0, 0, 5]
    scores = [3, 0, 8, 5]
    expected = np.round(100 * model.predict_proba(X), 1)
    np.testing.assert_array_equal(rendered["risks"].loc[scores].to_numpy(), expected)


@pytest.fixture
def fitted_card():
    data = pd.DataFrame({"rank": np.tile(np.arange(1, 6), 24)})
    X, _ = BinBinarizer().fit_transform(data)
    y = np.where(data["rank"] <= 2, -1, 1)
    model = FasterRisk(k=1, parent_size=2, child_size=2, select_top_m=1).fit(X, y)
    return model, X


def test_visualize_risk_card(fitted_card):
    model, X = fitted_card
    before = model.predict_proba(X)
    card = model.visualize_risk_card(list(X.columns), X, title="Sample risk")
    assert card.mode == "RGB"
    assert card.size == (1220, 490)
    # Check text inside the title and score row, excluding the box outlines.
    pixels = np.asarray(card)
    assert pixels[10:110, 310:910].min() < 50
    assert pixels[340:412, 320:900].min() < 50
    np.testing.assert_array_equal(model.predict_proba(X), before)


@pytest.mark.parametrize("extension", ["png", "pdf"])
def test_save_risk_card(fitted_card, tmp_path, extension):
    model, X = fitted_card
    path = tmp_path / f"card.{extension}"
    assert model.visualize_risk_card(list(X.columns), X, save_path=path) is None
    if extension == "png":
        with Image.open(path) as image:
            image.load()
            assert image.format == "PNG"
            assert image.size == (1220, 490)
    else:
        contents = path.read_bytes()
        assert contents.startswith(b"%PDF-")
        assert contents.rstrip().endswith(b"%%EOF")
