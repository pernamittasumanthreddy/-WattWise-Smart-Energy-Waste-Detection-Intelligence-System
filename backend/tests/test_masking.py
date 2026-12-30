from apps.common.masking import mask_secret, short_fingerprint


def test_masking_and_fingerprint():
    assert mask_secret("supersecret1234") == "***********1234"
    assert mask_secret("abc") == "***"
    fp1 = short_fingerprint("tok-abc")
    fp2 = short_fingerprint("tok-abc")
    assert fp1 == fp2 and len(fp1) == 12
    assert "tok-abc" not in fp1
