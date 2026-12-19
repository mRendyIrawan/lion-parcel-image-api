
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)

DATA_DIR = Path("data")


def test_blurry_image():
    image_bytes = (DATA_DIR / "Gambar4.jpg").read_bytes()

    with patch("app.main.download_image", return_value=image_bytes):
        with patch("app.main.describe_image") as mock_description:

            response = client.post(
                "/describe",
                json={"image_url": "https://example.com/Gambar4.jpg"}
            )

    assert response.status_code == 200
    assert response.json() == {"result": "blur"}

    mock_description.assert_not_called()

    print("Actual blurry image integration test: PASSED")


def test_clear_image():
    image_bytes = (DATA_DIR / "Gambar2.jpg").read_bytes()

    with patch("app.main.download_image", return_value=image_bytes):
        with patch(
            "app.main.describe_image",
            return_value="[MOCK] A clear image."
        ) as mock_description:

            response = client.post(
                "/describe",
                json={"image_url": "https://example.com/Gambar2.jpg"}
            )

    assert response.status_code == 200
    assert response.json() == {
        "result": "[MOCK] A clear image."
    }

    mock_description.assert_called_once()

    print("Actual clear image integration test: PASSED")

def test_missing_api_key():
    image_bytes = (DATA_DIR / "Gambar2.jpg").read_bytes()

    with patch("app.main.download_image", return_value=image_bytes):
        with patch(
            "app.main.describe_image",
            side_effect=RuntimeError("OPENAI_API_KEY environment variable is not set")
        ):
            response = client.post(
                "/describe",
                json={"image_url": "https://example.com/Gambar2.jpg"}
            )

    assert response.status_code == 503
    assert response.json() == {
        "detail": "OPENAI_API_KEY environment variable is not set"
    }

    print("Missing API key test: PASSED")

if __name__ == "__main__":
    test_blurry_image()
    test_clear_image()
    test_missing_api_key()

    print("\nAll integration tests passed.")

