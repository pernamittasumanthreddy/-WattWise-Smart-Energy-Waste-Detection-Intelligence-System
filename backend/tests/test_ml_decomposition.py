import numpy as np

from ml_engine.feature_engineering.decomposition import decompose_additive


def test_additive_decomposition_reconstructs():
    t = np.arange(48)
    y = 50.0 + 0.2 * t + 10.0 * np.sin(2 * np.pi * t / 24.0)
    res = decompose_additive(y.tolist(), period=24)
    recon = np.array(res["trend"]) + np.array(res["seasonal"]) + np.array(res["residual"])
    assert np.allclose(y, recon, atol=0.01)
