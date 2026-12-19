import ipaddress
import socket
from urllib.parse import urlparse

import requests


MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB
TIMEOUT = 15


def validate_image_url(url: str) -> None:
    parsed = urlparse(url)

    if parsed.scheme != "https":
        raise ValueError("Only HTTPS image URLs are accepted")

    if not parsed.hostname:
        raise ValueError("Invalid image URL")

    try:
        addresses = socket.getaddrinfo(
            parsed.hostname,
            None,
            type=socket.SOCK_STREAM
        )
    except socket.gaierror:
        raise ValueError("Unable to resolve image host")

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0])

        if not ip.is_global:
            raise ValueError("Private or non-public IP addresses are not allowed")


def download_image(url: str) -> bytes:
    validate_image_url(url)

    with requests.get(
        url,
        timeout=TIMEOUT,
        stream=True,
        allow_redirects=False
    ) as response:

        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")

        if not content_type.startswith("image/"):
            raise ValueError("URL does not point to an image")

        image_bytes = bytearray()

        for chunk in response.iter_content(chunk_size=8192):
            image_bytes.extend(chunk)

            if len(image_bytes) > MAX_IMAGE_SIZE:
                raise ValueError("Image exceeds the 10 MB limit")

        if not image_bytes:
            raise ValueError("Downloaded image is empty")

        return bytes(image_bytes)