import json

import numpy as np

from config import CONFIG
from utils.np_encoder import NPEncoder


def test_np_encoder_minifies_numpy_scalars_arrays_and_complex_values():
    payload = {
        "integer": np.int64(7),
        "float": np.float32(1.25),
        "array": np.array([[1, 2], [3, 4]]),
        "complex": complex(2, 3),
    }

    encoded = json.dumps(payload, cls=NPEncoder)

    assert encoded == (
        '{"integer":7,"float":1.25,"array":[[1,2],[3,4]],"complex":2.0}'
    )


def test_np_encoder_clamps_numpy_integer_values_to_big_number():
    encoded = json.dumps(
        {
            "positive": np.int64(CONFIG.BIG_NUMBER * 2),
            "negative": np.int64(-CONFIG.BIG_NUMBER * 2),
        },
        cls=NPEncoder,
    )

    assert json.loads(encoded) == {
        "positive": CONFIG.BIG_NUMBER,
        "negative": -CONFIG.BIG_NUMBER,
    }


def test_np_encoder_clamps_numpy_float32_values_to_big_number():
    encoded = json.dumps(
        {
            "positive": np.float32(CONFIG.BIG_NUMBER * 2),
            "negative": np.float32(-CONFIG.BIG_NUMBER * 2),
        },
        cls=NPEncoder,
    )

    assert json.loads(encoded) == {
        "positive": CONFIG.BIG_NUMBER,
        "negative": -CONFIG.BIG_NUMBER,
    }
