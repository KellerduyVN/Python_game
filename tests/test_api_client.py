import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "game"))

from api import decode_response


def test_api_client_preserves_json_array_responses():
    assert decode_response('[{"id":"phishing"}]') == [{"id": "phishing"}]


def test_api_client_reports_non_json_responses_as_errors():
    assert decode_response("not-json")["detail"]
