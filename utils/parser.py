
import json
from urllib.parse import urlsplit, parse_qs


class HTTPParser:
    """Analyse les requêtes HTTP/1.1."""

    SUPPORTED_METHODS = {"GET", "POST", "PUT", "DELETE"}

    MAX_BODY_SIZE = 10 * 1024 * 1024  # 10 Mo
    MAX_HEADER_SIZE = 65536

    @staticmethod
    def parse_request_line(line):
        """Analyse la première ligne HTTP."""

        try:
            method, target, version = line.split()

        except ValueError:
            raise ValueError("Invalid HTTP request line")

        method = method.upper()

        if method not in HTTPParser.SUPPORTED_METHODS:
            raise ValueError("Unsupported HTTP method")

        if version not in ("HTTP/1.0", "HTTP/1.1"):
            raise ValueError("Unsupported HTTP version")

        parsed_url = urlsplit(target)

        if parsed_url.scheme or parsed_url.netloc:
            raise ValueError("Absolute request targets are not supported")

        if not parsed_url.path.startswith("/"):
            raise ValueError("Invalid request path")

        return {
            "method": method,
            "path": parsed_url.path,
            "query_params": parse_qs(
                parsed_url.query,
                keep_blank_values=True
            )
        }

    @staticmethod
    def parse_headers(raw_headers):
        """Transforme les headers HTTP en dictionnaire."""

        headers = {}

        for line in raw_headers.split("\r\n"):

            if not line:
                continue

            if line[0] in " \t":
                raise ValueError("Folded headers are not supported")

            if ":" not in line:
                raise ValueError("Invalid HTTP header")

            key, value = line.split(":", 1)

            key = key.strip().lower()
            value = value.strip()

            if not key:
                raise ValueError("Empty HTTP header name")

            if any(not (c.isalnum() or c in "!#$%&'*+-.^_`|~")
                   for c in key):
                raise ValueError("Invalid HTTP header name")

            if any(ord(c) < 32 and c != "\t" for c in value):
                raise ValueError("Invalid HTTP header value")

            if key in headers:
                raise ValueError("Duplicate HTTP header")

            headers[key] = value

        return headers

    @staticmethod
    def parse_json(body):
        """Convertit un body JSON en objet Python."""

        try:
            return json.loads(body.decode("utf-8"))

        except (json.JSONDecodeError, UnicodeDecodeError):
            raise ValueError("Invalid JSON body")

    @classmethod
    async def read_request(cls, reader):
        """Lit et analyse une requête HTTP depuis le réseau."""

        # 1. Lire la ligne de requête
        request_line = await reader.readline()

        if not request_line:
            return None

        if not request_line.endswith(b"\r\n"):
            raise ValueError("Invalid request line")

        request_line = request_line.decode("iso-8859-1").strip()

        parsed = cls.parse_request_line(request_line)

        # 2. Lire les headers
        raw_headers = []
        total_size = len(request_line)

        while True:
            line = await reader.readline()

            if not line:
                raise ValueError("Incomplete HTTP headers")

            total_size += len(line)

            if total_size > cls.MAX_HEADER_SIZE:
                raise ValueError("HTTP headers too large")

            if line == b"\r\n":
                break

            try:
                raw_headers.append(
                    line.decode("iso-8859-1").rstrip("\r\n")
                )
            except UnicodeDecodeError:
                raise ValueError("Invalid HTTP headers")

        headers = cls.parse_headers("\r\n".join(raw_headers))

        # 3. Vérifier les headers de transfert
        if "transfer-encoding" in headers:
            raise ValueError("Transfer-Encoding not supported yet")

        # 4. Lire le Content-Length
        content_length = headers.get("content-length", "0")

        try:
            content_length = int(content_length)
        except ValueError:
            raise ValueError("Invalid Content-Length")

        if content_length < 0:
            raise ValueError("Invalid Content-Length")

        if content_length > cls.MAX_BODY_SIZE:
            raise ValueError("Request body too large")

        # 5. Lire exactement le nombre d'octets annoncé
        body = await reader.readexactly(content_length)

        return {
            **parsed,
            "headers": headers,
            "body": body
        }


# Il ne gère pas Transfer-Encoding: chunked.
# Il ne gère pas les requêtes sans Content-Length dont le corps est délimité autrement.
# Il ne valide pas correctement toutes les erreurs de syntaxe.
# Il ne gère pas les limites de taille des headers et du body.
# Il ne gère pas correctement toutes les subtilités de HTTP/1.1.


# 1. Socket réseau: Reçoit les données envoyées par le client.
# 2. StreamReader: Permet de lire progressivement les données reçues.
# 3. Request Line: 
#   Identifie la méthode: (GET, POST, PUT, DELETE), 
#   la ressource: /users?id=42
#   La version HTTP et le La ligne de statut: HTTP/1.1 200 OK ou  HTTP/1.1 405 Method Not Allowed.
#   hearder: au minimum Content-Type et Content-Length (en octets du body), séparés par \r\n, puis une ligne vide \r\n.
#   Body: JSON encodé en UTF-8 ({"items": [...]}(GET) ou un message d'erreur en 404/405)

## HTTP 2 : À la place, il utilise un format binaire organisé en frames (trames).
    #Une frame HEADERS contient les informations de la requête.
    #Une frame DATA contient le corps de la requête.
    #Les données peuvent être compressées avec HPACK.

## HTTP/3 conserve les concepts HTTP, mais utilise QUIC au lieu de TCP.
    #HTTP/3 utilise notamment QPACK pour compresser les headers.