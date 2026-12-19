
import os
from pathlib import Path

import pandas as pd

from app.image_processing import calculate_blur_score
from app.image_description import describe_image


DATA_DIR = Path("data")
OUTPUT_DIR = Path("output")
OUTPUT_FILE = OUTPUT_DIR / "results.csv"

BLUR_THRESHOLD = 100.0
MOCK_OPENAI = os.getenv("MOCK_OPENAI", "false").lower() == "true"


def process_dataset():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    results = []

    image_files = sorted(
        p for p in DATA_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png"}
    )

    for image_path in image_files:
        try:
            image_bytes = image_path.read_bytes()

            score = calculate_blur_score(image_bytes)

            if score < BLUR_THRESHOLD:
                classification = "blur"
                description = ""
                description_status = "not_required"

            else:
                classification = "clear"

                if MOCK_OPENAI:
                    description = "[MOCK] Image description not generated."
                    description_status = "mock"

                else:
                    description = describe_image(image_bytes)
                    description_status = "generated"

            results.append({
                "filename": image_path.name,
                "blur_score": round(score, 2),
                "classification": classification,
                "description": description,
                "description_status": description_status,
            })

            print(
                f"{image_path.name}: "
                f"{score:.2f} - {classification} - "
                f"{description_status}"
            )

        except Exception as error:
            results.append({
                "filename": image_path.name,
                "blur_score": None,
                "classification": "error",
                "description": "",
                "description_status": str(error),
            })

            print(f"Error processing {image_path.name}: {error}")

    dataframe = pd.DataFrame(results)
    dataframe.to_csv(OUTPUT_FILE, index=False)

    print(f"\nProcessed {len(results)} images.")
    print(f"CSV saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    process_dataset()
