
import json
from http.cookies import SimpleCookie


class Response:
    """Représente une réponse HTTP."""

    REASONS = {
        200: "OK",
        201: "Created",
        202: "Accepted",
        204: "No Content",
        301: "Moved Permanently",
        302: "Found",
        400: "Bad Request",
        401: "Unauthorized",
        403: "Forbidden",
        404: "Not Found",
        405: "Method Not Allowed",
        408: "Request Timeout",
        409: "Conflict",
        413: "Content Too Large",
        415: "Unsupported Media Type",
        422: "Unprocessable Content",
        429: "Too Many Requests",
        500: "Internal Server Error",
        501: "Not Implemented",
        502: "Bad Gateway",
        503: "Service Unavailable",
        504: "Gateway Timeout"
    }

    def __init__(self, body="", status=200, headers=None):
        if not isinstance(status, int) or not 100 <= status <= 599:
            raise ValueError("Invalid HTTP status")

        self.body = body
        self.status = status
        self.headers = dict(headers or {})

        self.stream_body = None
        self.cookies = []

    @classmethod
    def json(cls, data, status=200, headers=None):
        """Crée une réponse JSON."""

        body = json.dumps(
            data,
            ensure_ascii=False
        ).encode("utf-8")

        response_headers = {
            "Content-Type": "application/json; charset=utf-8"
        }

        if headers:
            response_headers.update(headers)

        return cls(body, status, response_headers)

    @classmethod
    def html(cls, content, status=200, headers=None):
        """Crée une réponse HTML."""

        response_headers = {
            "Content-Type": "text/html; charset=utf-8"
        }

        if headers:
            response_headers.update(headers)

        return cls(content, status, response_headers)

    @classmethod
    def text(cls, content, status=200, headers=None):
        """Crée une réponse texte."""

        response_headers = {
            "Content-Type": "text/plain; charset=utf-8"
        }

        if headers:
            response_headers.update(headers)

        return cls(content, status, response_headers)

    @classmethod
    def stream(cls, generator, status=200, headers=None):
        """Crée une réponse en streaming asynchrone."""

        if not hasattr(generator, "__aiter__"):
            raise TypeError("Stream requires an async iterable")

        response_headers = {
            "Content-Type": "text/plain; charset=utf-8"
        }

        if headers:
            response_headers.update(headers)

        response = cls(b"", status, response_headers)
        response.stream_body = generator

        return response

    def set_cookie(
        self,
        key,
        value,
        max_age=None,
        path="/",
        httponly=True,
        secure=False,
        samesite="Lax"
    ):
        """Ajoute un cookie à la réponse."""

        cookie = SimpleCookie()
        cookie[key] = value

        morsel = cookie[key]
        morsel["path"] = path
        morsel["httponly"] = httponly
        morsel["secure"] = secure
        morsel["samesite"] = samesite

        if max_age is not None:
            morsel["max-age"] = max_age

        self.cookies.append(morsel.OutputString())

    def _body_bytes(self):
        """Convertit le body en bytes."""

        if isinstance(self.body, bytes):
            return self.body

        if isinstance(self.body, str):
            return self.body.encode("utf-8")

        raise TypeError("Response body must be str or bytes")

    def _serialize_headers(self, streaming=False):
        """Construit les headers HTTP."""

        headers = dict(self.headers)

        headers.setdefault(
            "Content-Type",
            "text/plain; charset=utf-8"
        )

        headers["Connection"] = "close"

        if streaming:
            headers["Transfer-Encoding"] = "chunked"
            headers.pop("Content-Length", None)
        else:
            headers["Content-Length"] = str(
                len(self._body_bytes())
            )

        reason = self.REASONS.get(
            self.status,
            "Unknown"
        )

        result = (
            f"HTTP/1.1 {self.status} {reason}\r\n"
        ).encode("ascii")

        for key, value in headers.items():
            key = str(key)
            value = str(value)

            if (
                not key
                or any(not (c.isalnum() or c in "!#$%&'*+-.^_`|~")
                       for c in key)
                or "\r" in value
                or "\n" in value
            ):
                raise ValueError("Invalid response header")

            result += f"{key}: {value}\r\n".encode("latin-1")

        for cookie in self.cookies:
            result += f"Set-Cookie: {cookie}\r\n".encode("latin-1")

        return result + b"\r\n"

    def to_bytes(self):
        """Sérialise une réponse non-streaming."""

        if self.stream_body is not None:
            raise TypeError("Streaming response must be sent asynchronously")

        return self._serialize_headers() + self._body_bytes()
