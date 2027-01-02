# coding:utf8
"""
Warn the user through the on-screen display when Syncplay cannot reach the
internet, so that a lost internet connection is not mistaken for a Syncplay
server problem.
"""
import socket

from twisted.internet import task, threads

# Well-known public hosts, used instead of the Syncplay server so that a missing
# internet connection can be told apart from an unreachable server.
CONNECTION_CHECK_HOSTS = [("1.1.1.1", 443), ("8.8.8.8", 53)]
CONNECTION_CHECK_TIMEOUT = 2.0
CONNECTION_CHECK_INTERVAL = 5.0

NO_INTERNET_CONNECTION_MESSAGE = "No internet connection"


def hasInternetConnection(hosts=None, timeout=CONNECTION_CHECK_TIMEOUT):
    """
    Check whether this computer can reach the internet by opening a short-lived
    TCP connection to well-known public hosts.

    This blocks for up to `timeout` seconds per host, so call it off the reactor
    thread.
    """
    if hosts is None:
        hosts = CONNECTION_CHECK_HOSTS
    for host, port in hosts:
        try:
            socket.create_connection((host, port), timeout=timeout).close()
            return True
        except OSError:
            continue
    return False


class InternetConnectionMonitor(object):
    """
    While the client is not connected to a server, check whether the internet
    connection is still available and show a message on the player's OSD when it
    is not.

    Nothing is checked while the client is connected, so a normal session does
    not poll the network. Nothing is checked before the first connection attempt
    either, because at that point the state is unknown and a session over a LAN
    with no internet access must not produce a warning.
    """

    def __init__(self, client, interval=CONNECTION_CHECK_INTERVAL):
        self._client = client
        self._interval = interval
        self._notified = False
        self._wasLoggedIn = False
        self._loop = task.LoopingCall(self.check)

    def start(self):
        self._loop.start(self._interval, now=False)

    def stop(self):
        if self._loop.running:
            self._loop.stop()

    def check(self):
        if self._isConnectedToServer():
            self._wasLoggedIn = True
            self._notified = False
            return None
        if not self._shouldWarn():
            return None
        connectionCheck = threads.deferToThread(hasInternetConnection)
        connectionCheck.addCallback(self._connectionChecked)
        # Without a result it is better to stay quiet than to warn wrongly.
        connectionCheck.addErrback(lambda failure: None)
        return connectionCheck

    def _isConnectedToServer(self):
        protocol = getattr(self._client, "_protocol", None)
        return protocol is not None and protocol.logged

    def _shouldWarn(self):
        """
        Warn only after this client has logged in before, or after a connection
        attempt has failed. Until then there is nothing to report.
        """
        if self._wasLoggedIn:
            return True
        return getattr(self._client, "reconnecting", False)

    def _connectionChecked(self, hasInternet):
        if hasInternet:
            self._notified = False
            return
        if self._notified:
            return
        self._notified = True
        self._client.ui.showMessage(NO_INTERNET_CONNECTION_MESSAGE)
