"""Reintento cuando MariaDB corta la conexión.

Propósito: no tratar el despertar del servidor como un fallo definitivo.
Contexto: el primer enlace tras el reposo responde con el código 2013.
@author Cristian Deysdayr Jimenez
"""

import threading
import time

import pymysql
import pytest

from config.mysql_retry import open_mariadb


def test_retries_a_lost_connection(monkeypatch):
    """Un corte transitorio se vuelve a intentar hasta abrir."""
    calls = {"n": 0}

    def connect():
        calls["n"] += 1
        if calls["n"] < 3:
            raise pymysql.err.OperationalError(2013, "Lost connection")
        return "abierta"

    monkeypatch.setattr("config.mysql_retry.time.sleep", lambda _seconds: None)
    assert open_mariadb(connect) == "abierta"
    assert calls["n"] == 3


def test_retries_when_the_driver_type_does_not_match(monkeypatch):
    """Un corte con otro tipo de excepción también espera y reintenta."""
    calls = {"n": 0}

    def connect():
        calls["n"] += 1
        if calls["n"] == 1:
            raise ConnectionResetError(104, "Connection reset by peer")
        return "abierta"

    monkeypatch.setattr("config.mysql_retry.time.sleep", lambda _seconds: None)
    assert open_mariadb(connect) == "abierta"
    assert calls["n"] == 2


def test_access_denied_is_not_retried():
    """Una clave rechazada no espera los reintentos del despertar."""

    def connect():
        raise pymysql.err.OperationalError(1045, "Access denied")

    with pytest.raises(pymysql.err.OperationalError):
        open_mariadb(connect)


def test_only_one_handshake_runs_at_a_time():
    """Dos aperturas no entran juntas: el aluvión es lo que corta MariaDB."""
    state = {"open": 0, "max": 0}
    guard = threading.Lock()

    def connect():
        with guard:
            state["open"] += 1
            state["max"] = max(state["max"], state["open"])
        time.sleep(0.05)
        with guard:
            state["open"] -= 1
        return "abierta"

    threads = [threading.Thread(target=lambda: open_mariadb(connect)) for _ in range(2)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert state["max"] == 1
