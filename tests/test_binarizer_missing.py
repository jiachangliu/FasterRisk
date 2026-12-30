"""Missing values get an extra indicator without consuming a numeric threshold."""

import numpy as np
import pandas as pd
import pytest

from fasterrisk.binarization_util import BinBinarizer


@pytest.mark.parametrize("missing_first", [True, False])
@pytest.mark.parametrize("whether_interval", [False, True])
def test_missing_indicator_keeps_binary_split(missing_first, whether_interval):
    frame = pd.DataFrame({"flag": [0.0, 1.0, np.nan, 1.0], "age": [20, 30, 20, 30]})
    if not missing_first:
        frame = frame[["age", "flag"]]
    encoder = BinBinarizer(
        max_num_thresholds_per_feature=2,
        whether_interval=whether_interval,
        group_sparsity=True,
    )

    encoded, groups = encoder.fit_transform(frame)

    np.testing.assert_array_equal(encoded["flag_isNaN"], [0, 0, 1, 0])
    np.testing.assert_array_equal(encoded["flag<=0.0"], [1, 0, 0, 0])
    np.testing.assert_array_equal(groups, [0, 0, 1] if missing_first else [0, 1, 1])


def test_missing_indicator_preserves_sampled_thresholds():
    # Replacing a duplicate leaves the distinct values used by uniform sampling intact.
    complete = pd.DataFrame({"a": [1, 2, 3, 4, 5, 6, 7, 1], "b": range(8)}, dtype=float)
    missing = complete.copy()
    missing.loc[7, "a"] = np.nan
    baseline = BinBinarizer(max_num_thresholds_per_feature=4)
    encoder = BinBinarizer(max_num_thresholds_per_feature=4)

    expected, _ = baseline.fit_transform(complete)
    encoder.fit(missing)
    actual, _ = encoder.transform(complete)

    # The next column uses the same random generator as the first.
    pd.testing.assert_frame_equal(actual.drop(columns="a_isNaN"), expected)


def test_all_missing_first_column():
    frame = pd.DataFrame({"flag": [np.nan, np.nan], "age": [20, 30]})
    with pytest.raises(ValueError, match="Column 'flag' has no non-NaN values"):
        BinBinarizer().fit(frame)
