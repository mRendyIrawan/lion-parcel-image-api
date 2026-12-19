
from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app


client = TestClient(app)


def test_blurry_image():
    with patch("app.main.download_image", return_value=b"fake image"):
        with patch("app.main.Image.open") as mock_image:
            mock_image.return_value.__enter__.return_value.format = "JPEG"

            with patch("app.main.is_blurry", return_value=True):
                response = client.post(
                    "/describe",
                    json={"image_url": "https://example.com/blurry.jpg"}
                )

    assert response.status_code == 200
    assert response.json() == {"result": "blur"}

    print("Blurry image test: PASSED")



def test_clear_image():
    with patch("app.main.download_image", return_value=b"fake image"):
        with patch("app.main.Image.open") as mock_image:
            mock_image.return_value.__enter__.return_value.format = "JPEG"

            with patch("app.main.is_blurry", return_value=False):
                with patch(
                    "app.main.describe_image",
                    return_value="A parcel delivery vehicle."
                ) as mock_description:

                    response = client.post(
                        "/describe",
                        json={"image_url": "https://example.com/clear.jpg"}
                    )

    assert response.status_code == 200
    assert response.json() == {
        "result": "A parcel delivery vehicle."
    }

    mock_description.assert_called_once()

    print("Clear image test: PASSED")


def test_blurry_image_http():
    with patch(
        "app.main.download_image",
        return_value=b"fake blurry image"
    ):
        with patch("app.main.Image.open") as mock_image:
            mock_image.return_value.__enter__.return_value.format = "JPEG"

            with patch("app.main.is_blurry", return_value=True):
                response = client.post(
                    "/describe",
                    json={"image_url": "https://example.com/blurry.jpg"}
                )

    assert response.status_code == 200
    assert response.json() == {"result": "blur"}

    print("Blurry image HTTP test: PASSED")

# if __name__ == "__main__":
#     test_blurry_image()
#     test_clear_image()

#     print("\nAll API tests passed.")

if __name__ == "__main__":
    test_blurry_image()
    test_clear_image()
    test_blurry_image_http()

    print("\nAll API tests passed.")

