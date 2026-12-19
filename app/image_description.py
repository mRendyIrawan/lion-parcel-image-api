import base64
import os

from openai import OpenAI


def describe_image(image_bytes: bytes, content_type: str = "image/jpeg") -> str:
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable is not set")

    client = OpenAI(api_key=api_key)

    encoded_image = base64.b64encode(image_bytes).decode("utf-8")

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": "Describe the visible contents of this image concisely and objectively."
                    },
                    {
                        "type": "input_image",
                        "image_url": f"data:{content_type};base64,{encoded_image}"
                    }
                ]
            }
        ]
    )

    return response.output_text.strip()