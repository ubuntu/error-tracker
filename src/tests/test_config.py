from unittest.mock import patch

import pytest

from errortracker import config


@pytest.mark.parametrize(
    "value, expected",
    [
        ("True", True),
        ("False", False),
        (" true ", True),
        ("false", False),
        (True, True),
        (False, False),
    ],
)
def test_lp_use_staging_enabled(value, expected):
    with patch.object(config, "lp_use_staging", value):
        assert config.lp_use_staging_enabled() is expected
