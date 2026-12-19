
from pathlib import Path

from app.image_processing import calculate_blur_score, is_blurry


DATA_DIR = Path("data")


def test_image_processing():
    image_files = sorted(
        DATA_DIR.glob("*.jpg"),
        key=lambda p: int(p.stem.replace("Gambar", ""))
    )

    assert len(image_files) == 11, (
        f"Expected 11 images, found {len(image_files)}"
    )

    for image_path in image_files:
        image_bytes = image_path.read_bytes()

        score = calculate_blur_score(image_bytes)
        blurry = is_blurry(image_bytes)

        classification = "blur" if blurry else "clear"

        print(
            f"{image_path.name}: "
            f"{score:.2f} - {classification}"
        )

    print(f"\nSuccessfully processed {len(image_files)} images.")


if __name__ == "__main__":
    test_image_processing()

