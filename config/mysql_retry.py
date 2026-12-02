"""Reintento de conexión a MariaDB.

Propósito: Layerbase corta el enlace si varias peticiones lo despiertan a la vez.
Contexto: al abrir la cuenta salen muchas solicitudes; una sola abre el enlace
y el resto espera, en vez de responder 500.
@author Cristian Deysdayr Jimenez
"""

import threading
import time
from pathlib import Path

import pymysql

LOST_CONNECTION = {2006, 2013}
ATTEMPTS = 6
WAIT_SECONDS = (4, 4, 5, 5, 6)
LOCK_PATH = Path("/tmp/agrotech-mariadb.lock")

_gate = threading.Lock()


def open_mariadb(connect):
    """Abre la conexión. Si el servidor la corta, reintenta en solitario.

    Las demás aperturas esperan a que esta termine: un aluvión de enlaces
    nuevos hace que Layerbase los reinicie todos.

    @param connect: función sin argumentos que devuelve la conexión.
    @returns La conexión abierta.
    @raises pymysql.err.OperationalError: otro fallo, o el corte tras los intentos.
    """
    with _gate:
        return _open_alone(connect)


def _open_alone(connect):
    """Reintenta el corte mientras ninguna otra apertura está en curso."""
    held = _lock_file()
    try:
        for attempt in range(ATTEMPTS):
            try:
                return connect()
            except pymysql.err.OperationalError as exc:
                code = exc.args[0] if exc.args else None
                if code not in LOST_CONNECTION or attempt == ATTEMPTS - 1:
                    raise
                time.sleep(WAIT_SECONDS[attempt])
        return None
    finally:
        _unlock_file(held)


def _lock_file():
    """Bloquea entre procesos del mismo contenedor. En Windows no aplica."""
    try:
        import fcntl
    except ImportError:
        return None
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    handle = LOCK_PATH.open("a")
    fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
    return handle


def _unlock_file(handle):
    """Suelta el bloqueo de archivo si se tomó."""
    if handle is None:
        return
    import fcntl

    fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
    handle.close()
