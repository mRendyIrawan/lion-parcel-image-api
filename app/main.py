
import os
from io import BytesIO

import requests
from fastapi import FastAPI, HTTPException
from openai import OpenAIError
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel

from app.image_downloader import download_image
from app.image_processing import is_blurry
from app.image_description import describe_image


app = FastAPI(
    title="Lion Parcel Image API",
    description="Detects blurry images and describes clear images.",
    version="1.0.0",
)


class ImageRequest(BaseModel):
    image_url: str


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/describe")
def describe_image_endpoint(request: ImageRequest):
    try:
        image_bytes = download_image(request.image_url)

        with Image.open(BytesIO(image_bytes)) as image:
            image_format = image.format

        content_types = {
            "JPEG": "image/jpeg",
            "PNG": "image/png",
            "WEBP": "image/webp",
            "GIF": "image/gif",
        }

        content_type = content_types.get(image_format)

        if not content_type:
            raise ValueError("Unsupported image format")

        if is_blurry(image_bytes):
            return {"result": "blur"}

        mock_openai = os.getenv("MOCK_OPENAI", "false").lower() == "true"

        if mock_openai:
            description = "[MOCK] A parcel delivery image."
        else:
            description = describe_image(
                image_bytes,
                content_type=content_type,
            )

        return {"result": description}

    except (ValueError, UnidentifiedImageError) as error:
        raise HTTPException(status_code=400, detail=str(error))

    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Unable to download the image",
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        )

    except OpenAIError:
        raise HTTPException(
            status_code=502,
            detail="Image description service failed",
        )
