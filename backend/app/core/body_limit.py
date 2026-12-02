import json

from starlette.responses import JSONResponse


def reject_constant(value):
    raise ValueError("JSON numbers must be finite")


class BodyLimitMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] in ("GET", "HEAD", "OPTIONS"):
            return await self.app(scope, receive, send)
        chunks = []
        size = 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            size += len(chunk)
            if size > 5 * 1024 * 1024 + 65536:
                return await JSONResponse(
                    {"detail": "Request body exceeds the 5 MB upload limit"}, status_code=413
                )(scope, receive, send)
            chunks.append(chunk)
            if not message.get("more_body"):
                break
        body = b"".join(chunks)
        content_type = (
            dict(scope.get("headers", [])).get(b"content-type", b"").split(b";", 1)[0].lower()
        )
        if content_type == b"application/json" or content_type.endswith(b"+json"):
            try:
                json.loads(body, parse_constant=reject_constant)
            except (ValueError, UnicodeError, RecursionError):
                return await JSONResponse(
                    {"detail": "Request must contain valid JSON with finite numbers"},
                    status_code=400,
                )(scope, receive, send)
        replayed = False

        async def replay():
            nonlocal replayed
            if not replayed:
                replayed = True
                return {"type": "http.request", "body": body, "more_body": False}
            return await receive()

        return await self.app(scope, replay, send)
