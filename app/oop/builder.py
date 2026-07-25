from dataclasses import dataclass


@dataclass(frozen=True)
class HttpRequest:
    url: str
    method: str
    headers: dict[str, str]

    class Builder:
        def __init__(self):
            self._url = ""
            self._method = ""
            self._headers = {}

        def url(self, url: str) -> "HttpRequest.Builder":
            self._url = url
            return self

        def method(self, method: str) -> "HttpRequest.Builder":
            self._method = method
            return self

        def headers(self, headers: dict[str, str]) -> "HttpRequest.Builder":
            self._headers = headers
            return self

        def header(self, key: str, value: str) -> "HttpRequest.Builder":
            self._headers[key] = value
            return self

        def build(self) -> "HttpRequest":
            return HttpRequest(self._url, self._method, self._headers)


request = (
    HttpRequest.Builder()
    .url("url")
    .method("GET")
    .headers({})
    .header("key", "value")
    .build()
)
