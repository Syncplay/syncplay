# coding:utf8
"""
Regression tests for issue #773: "Sometimes after reconnecting time is set to 00:00:00".

When every watcher of a non-persistent room disconnects, the room is deleted
(RoomManager._deleteRoomIfEmpty) and silently re-created from scratch when a
client reconnects.  A freshly created Room publishes fabricated playstate
("position": 0, "paused": true, "setBy": None) until the watcher poll in
Room.getPosition() starts (age > 1), which makes a reconnecting client that
still has a live player rewind to 00:00 ("Rewinded due to time difference with
None", see https://github.com/Syncplay/syncplay/issues/773).

These tests pin the contract: a room that has never received real playstate
must report "no position" (None) instead of fabricated 0, the wire format must
omit the playstate in that case, and the client must not rewind a live player
on such bootstrap states - while preserving all established-room behavior.
"""
import time
import unittest

from syncplay import constants
from syncplay.client import SyncplayClient
from syncplay.protocols import SyncServerProtocol
from syncplay.server import Room, ControlledRoom, Watcher


class StubConnector(object):
    def __init__(self):
        self.watcher = None

    def setWatcher(self, watcher):
        self.watcher = watcher


class StubServer(object):
    def sendState(self, watcher, doSeek=False, forcedUpdate=False):
        pass

    def sendFileUpdate(self, watcher):
        pass


def makeWatcher(name, position=None, file_=None):
    watcher = Watcher(StubServer(), StubConnector(), name)
    if file_ is not None:
        watcher.setFile(file_)
    if position is not None:
        watcher.setPosition(position)
    return watcher


class RoomBootstrapTest(unittest.TestCase):
    """A freshly re-created room must not publish fabricated playstate."""

    def test_fresh_room_reports_no_position(self):
        room = Room("13371", None)
        self.assertIsNone(room.getPosition())

    def test_fresh_room_with_unreported_watcher_reports_no_position(self):
        room = Room("13371", None)
        room.addWatcher(makeWatcher("anya"))
        self.assertIsNone(room.getPosition())

    def test_fresh_controlled_room_reports_no_position(self):
        room = ControlledRoom("13371", None)
        self.assertIsNone(room.getPosition())

    def test_room_adopts_watcher_position_once_reported(self):
        room = Room("13371", None)
        watcher = makeWatcher("anya", position=3059.0, file_={"name": "movie.mkv", "duration": 3559})
        room.addWatcher(watcher)
        room._lastUpdate = time.time() - 2  # simulate a poll tick after age > 1
        self.assertEqual(room.getPosition(), 3059.0)
        self.assertEqual(room.getSetBy(), watcher)

    def test_established_room_keeps_advancing_cached_position(self):
        room = Room("13371", None)
        watcher = makeWatcher("anya", position=3059.0)
        room.addWatcher(watcher)
        room._lastUpdate = time.time() - 2
        room.getPosition()  # establishes state via the watcher poll
        room._playState = Room.STATE_PLAYING  # movie resumed after the poll
        room._lastUpdate = time.time() - 0.5  # within the poll interval: cached path
        self.assertGreater(room.getPosition(), 3059.0)

    def test_room_publishes_legacy_blank_after_grace_for_old_clients(self):
        room = Room("13371", None)
        room.addWatcher(makeWatcher("anya"))  # watcher never reports (old client)
        room._statePendingSince = time.time() - (constants.SERVER_STATELESS_GRACE + 1)
        self.assertEqual(room.getPosition(), 0)

    def test_room_position_is_not_poisoned_by_unreported_watcher_poll(self):
        room = Room("13371", None)
        room.addWatcher(makeWatcher("anya"))
        room._lastUpdate = time.time() - 2  # poll tick with no reported position
        self.assertIsNone(room.getPosition())
        unruhe = makeWatcher("Unruhe", file_={"name": "movie.mkv"})
        room.addWatcher(unruhe)
        unruhe.setPosition(1234.0)  # client reports its position after joining
        room._lastUpdate = time.time() - 2
        self.assertEqual(room.getPosition(), 1234.0)


class SendStateTest(unittest.TestCase):
    """The wire format must carry "no ground truth" instead of fabricated 0."""

    def _protocol(self):
        class RecordingProtocol(SyncServerProtocol):
            def __init__(self):
                SyncServerProtocol.__init__(self, None)
                self.sent = []

            def sendMessage(self, dict_):
                self.sent.append(dict_)

        return RecordingProtocol()

    def test_send_state_omits_playstate_for_stateless_room(self):
        protocol = self._protocol()
        protocol.sendState(None, True, False, None, False)
        state = protocol.sent[-1]["State"]
        self.assertNotIn("playstate", state)
        self.assertIn("ping", state)

    def test_send_state_keeps_zero_position_for_established_room(self):
        protocol = self._protocol()
        protocol.sendState(0, True, False, None, False)
        self.assertEqual(protocol.sent[-1]["State"]["playstate"]["position"], 0)

    def test_send_state_keeps_playstate_for_known_position(self):
        protocol = self._protocol()
        protocol.sendState(3059.5, False, False, None, False)
        self.assertEqual(protocol.sent[-1]["State"]["playstate"]["position"], 3059.5)


class RecordingPlayer(object):
    def __init__(self):
        self.paused = None
        self.positions = []
        self.speedSupported = False

    def setPaused(self, paused):
        self.paused = paused

    def setPosition(self, position):
        self.positions.append(position)


class StubUI(object):
    def showMessage(self, message, noOsd=False):
        pass

    def showDebugMessage(self, message):
        pass

    def showErrorMessage(self, message):
        pass


class StubUserlist(object):
    class CurrentUser(object):
        file = {"name": "movie.mkv", "duration": 3559}
        username = "anya"

        def canControl(self):
            return True

    def __init__(self):
        self.currentUser = self.CurrentUser()


def makeClient(playerPosition, lastGlobalUpdate=time.time(), globalPaused=False):
    client = SyncplayClient.__new__(SyncplayClient)
    client._player = RecordingPlayer()
    client._playerPosition = playerPosition
    client._playerPaused = False
    client._lastPlayerUpdate = time.time()
    client._globalPaused = globalPaused
    client._globalPosition = playerPosition
    client._lastGlobalUpdate = lastGlobalUpdate
    client.lastLeftTime = 0
    client.setPosition = lambda position: client._player.setPosition(position)
    client.userlist = StubUserlist()
    client.ui = StubUI()
    client.getUsername = lambda: "anya"
    client._config = {
        "rewindThreshold": constants.DEFAULT_REWIND_THRESHOLD,
        "slowdownThreshold": 5,
        "rewindOnDesync": True,
        "fastforwardOnDesync": False,
        "slowOnDesync": False,
        "dontSlowDownWithMe": False,
    }
    return client


class ClientBootstrapGuardTest(unittest.TestCase):
    """A reconnecting client must not rewind a live player on bootstrap state."""

    def test_client_ignores_bootstrap_state_for_live_player(self):
        # The #773 scenario: player at ~50:59, room re-created, server answers
        # {"position": 0, "paused": true, "setBy": null}.
        client = makeClient(playerPosition=3059.0)
        client._changePlayerStateAccordingToGlobalState(0, True, False, None)
        self.assertEqual(client._player.positions, [])
        self.assertIsNone(client._player.paused)
        self.assertIsNotNone(client._lastGlobalUpdate)

    def test_client_still_rewinds_for_real_time_difference(self):
        client = makeClient(playerPosition=3059.0)
        client._changePlayerStateAccordingToGlobalState(3050.0, False, False, "Unruhe")
        self.assertEqual(client._player.positions, [3050.0])

    def test_client_fresh_join_still_applies_bootstrap(self):
        client = makeClient(playerPosition=0.0, lastGlobalUpdate=None)
        client._changePlayerStateAccordingToGlobalState(0, True, False, None)
        self.assertNotEqual(client._player.positions, [])
        self.assertTrue(all(position == 0 for position in client._player.positions))
        self.assertIs(client._player.paused, True)


if __name__ == "__main__":
    unittest.main()
