
import json
from http.cookies import SimpleCookie


class Request:
    """Représente une requête HTTP."""

    def __init__(
        self,
        method,
        path,
        headers=None,
        query_params=None,
        body=b"",
        version="HTTP/1.1"
    ):
        self.method = method
        self.path = path
        self.headers = headers or {}
        self.query_params = query_params or {}
        self.path_params = {}
        self.body = body
        self.version = version

        self._json_cache = None
        self._json_loaded = False

    async def json(self):
        """Décode le body JSON."""

        if self._json_loaded:
            return self._json_cache

        if not self.body:
            self._json_cache = None
            self._json_loaded = True
            return None

        content_type = self.header("content-type", "")

        if "application/json" not in content_type.lower():
            raise ValueError("Content-Type must be application/json")

        try:
            self._json_cache = json.loads(
                self.body.decode("utf-8")
            )

            self._json_loaded = True

            return self._json_cache

        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise ValueError("Invalid JSON body") from error

    def query(self, key, default=None):
        """Récupère un paramètre URL."""

        values = self.query_params.get(key)

        if values is None:
            return default

        return values[0] if values else default

    def query_list(self, key):
        """Récupère toutes les valeurs d'un paramètre."""

        return self.query_params.get(key, [])

    def header(self, key, default=None):
        """Récupère un header HTTP."""

        return self.headers.get(key.lower(), default)

    @property
    def cookies(self):
        """Récupère les cookies du client."""

        cookie = SimpleCookie()

        cookie.load(self.header("cookie", ""))

        return {
            name: morsel.value
            for name, morsel in cookie.items()
        }

    @property
    def content_length(self):
        """Retourne la taille du body."""

        return len(self.body)

    @property
    def is_json(self):
        """Vérifie si le contenu est du JSON."""

        return "application/json" in self.header(
            "content-type", ""
        ).lower()
