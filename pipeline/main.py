"""Private ASGI liveness check. No draft access, authoring, or verification routes."""


async def app(scope, receive, send):
    if scope["type"] == "lifespan":
        while True:
            event = await receive()
            if event["type"] == "lifespan.startup":
                await send({"type": "lifespan.startup.complete"})
            elif event["type"] == "lifespan.shutdown":
                await send({"type": "lifespan.shutdown.complete"})
                return
    if scope["type"] != "http":
        return
    headers = [(b"content-type", b"application/json"), (b"cache-control", b"no-store")]
    if scope["path"] != "/health":
        status, body = 404, b'{"error":"not found"}'
    elif scope["method"] not in ("GET", "HEAD"):
        headers.append((b"allow", b"GET, HEAD"))
        status, body = 405, b'{"error":"method not allowed"}'
    else:
        status, body = 200, b'{"status":"ok"}'
    headers.append((b"content-length", str(len(body)).encode()))
    await send({"type": "http.response.start", "status": status, "headers": headers})
    await send({"type": "http.response.body", "body": b"" if scope["method"] == "HEAD" else body})
