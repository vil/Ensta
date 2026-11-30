import os
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import requests


class MediaResolver:
    def resolve_url(self, url: str) -> Path:
        parsed_url = urlparse(str(url))
        if not parsed_url.scheme:
            return Path(url)
        url_path = Path(parsed_url.path)
        prefix = f"{url_path.stem or 'ensta'}-"
        with requests.get(url, stream=True, timeout=(10, 60)) as response:
            response.raise_for_status()
            file_descriptor, file_name = tempfile.mkstemp(
                prefix=prefix, suffix=url_path.suffix
            )
            file_path = Path(file_name)
            succeeded = False
            try:
                with os.fdopen(file_descriptor, "wb") as output_stream:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            output_stream.write(chunk)
                succeeded = True
            finally:
                if not succeeded:
                    file_path.unlink(missing_ok=True)

        return file_path
