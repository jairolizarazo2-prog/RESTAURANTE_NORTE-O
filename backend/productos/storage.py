from pathlib import Path
from django.conf import settings
from django.core.files.storage import FileSystemStorage


class FrontendImageStorage(FileSystemStorage):

    def __init__(self, *args, **kwargs):
        kwargs["location"] = Path(settings.BASE_DIR) / "frontend" / "img" / "productos"
        kwargs["base_url"] = "/static/img/productos/"
        super().__init__(*args, **kwargs)
