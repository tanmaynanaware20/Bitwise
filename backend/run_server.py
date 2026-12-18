import socket
import uvicorn
from app.config import settings


def create_bound_sockets(port: int) -> list[socket.socket]:
    sockets: list[socket.socket] = []

    sock4 = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock4.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock4.bind(("0.0.0.0", port))
    sock4.listen(128)
    sockets.append(sock4)

    try:
        sock6 = socket.socket(socket.AF_INET6, socket.SOCK_STREAM)
        sock6.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock6.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
        sock6.bind(("::", port))
        sock6.listen(128)
        sockets.append(sock6)
    except OSError:
        pass

    return sockets


if __name__ == "__main__":
    bound_sockets = create_bound_sockets(settings.PORT)
    config = uvicorn.Config("app.main:app", host="0.0.0.0", port=settings.PORT, log_level="info")
    server = uvicorn.Server(config)
    server.run(sockets=bound_sockets)
