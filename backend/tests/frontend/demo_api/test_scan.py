from backend.main import run_security_assessment


def test_security_scan():
    result = run_security_assessment()

    assert result["tests_run"] == 4
    assert result["passed"] == 4
    assert result["failed"] == 0


def test_missing_authentication_is_detected():
    result = run_security_assessment()

    titles = [
        finding["title"]
        for finding in result["findings"]
    ]

    assert "Missing Authentication" in titles