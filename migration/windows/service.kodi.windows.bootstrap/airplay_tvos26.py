"""Playing a web video or a file on a TV with tvOS 26 and newer (PC #134: the TV accepted POST /play, answered HTTP 500 to every playback-info poll and only showed a loading circle).

pyatv 0.18.0 still plays a video the old way (POST /play, then polling GET /playback-info). From tvOS 26 the TV wants the newer flow, which pyatv's open pull request 2846 describes (the same
symptom is pyatv issues 2906 and 2821): a stream of type 130 is set up, the video is queued with `POST /command` messages (insertPlayQueueItem, setProperty, setRate), and what the TV is doing
comes back on the event channel (playbackState), not from a poll. This module puts that flow into the running pyatv without changing its files: apply() swaps four methods.
The requests follow the pull request; where the TV's answer is not known yet the helper logs it, so the next PC log shows it.
"""
import asyncio
import plistlib
import time
from uuid import uuid4

SESSION_ID = str(uuid4()).upper()
USER_AGENT = 'AirPlay/870.14.1'
ACTIVE = {'protocol': None, 'state': None, 'events': 0, 'command_error': None, 'position': None, 'duration': None, 'at': None, 'unhandled_url': False}
WAIT_SECONDS = 240      # a big file is scanned by the TV through the relay: minutes (PC #137), so the wait for the first 'playing' is long; Stop cancels it at any time
FALLBACK_SECONDS = 15   # `start` is answered after this long even when the TV said nothing yet (the video is then shown as 'preparing')


def reset():
    ACTIVE.update(protocol=None, state=None, events=0, command_error=None, position=None, duration=None, at=None, unhandled_url=False)


def start_decision(state, command_error, elapsed, fallback=FALLBACK_SECONDS):
    """What the helper's `start` does now: 'failed' (a command was refused or the TV stopped), 'playing' (the TV reported loading or playing), 'fallback' (nothing heard for `fallback` s), else 'wait'."""
    if command_error or state == 'stopped':
        return 'failed'
    if state in ('loading', 'playing'):
        return 'playing'
    return 'fallback' if elapsed >= fallback else 'wait'


def event_progress(plist):
    """(position, duration) in seconds named by an event message (top level or in params), None for what it does not name."""
    found = {}
    for source in (plist, (plist or {}).get('params') if isinstance(plist, dict) else None):
        if not isinstance(source, dict):
            continue
        for key, names in (('position', ('position', 'currentTime', 'elapsedTime')), ('duration', ('duration', 'totalTime', 'total_time'))):
            for name in names:
                value = source.get(name)
                if isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0 and key not in found:
                    found[key] = float(value)
    return found.get('position'), found.get('duration')


def progress(active, now, playing=None):
    """(position, total) to show: (None, None) when the TV never said, (position, None) while it named a position but no length yet (board F). While playing the last position is
    carried forward with the clock."""
    position, duration, at = active.get('position'), active.get('duration'), active.get('at')
    if position is None:
        return None, None
    if not duration:
        return position, None
    if (playing if playing is not None else active.get('state') == 'playing') and at is not None:
        position += max(0.0, now - at)
    return min(position, duration), duration


def command_body(data):
    """The body of POST /command: a plist whose params.data is the command as a binary plist."""
    return plistlib.dumps({'params': {'data': plistlib.dumps(data, fmt=plistlib.FMT_BINARY, sort_keys=False)}}, fmt=plistlib.FMT_BINARY)


def play_commands(url, position, item_uuid):
    """The queue messages that start a video: queue it, the two properties the Apple player sets, then play at normal speed."""
    commands = [
        {'type': 'insertPlayQueueItem', 'item': {'uuid': item_uuid, 'mediaType': 'file', 'Content-Location': url}},
        {'type': 'setProperty', 'value': True, 'property': 'isInterestedInDateRange', 'item': {'uuid': item_uuid}},
        {'type': 'setProperty', 'value': 1, 'property': 'actionAtItemEnd'},
        {'type': 'setRate', 'rate': 1.0},
    ]
    if position:
        commands[0]['item']['Start-Position-Seconds'] = position
    return commands


def event_state(plist):
    """The state a playbackState event names ('playing', 'paused', 'stopped', ...), or None for any other message."""
    if not isinstance(plist, dict) or plist.get('type') != 'playbackState':
        return None
    params = plist.get('params')
    return str((params or {}).get('playbackState') or plist.get('name') or '') or None


SAY = [lambda text: None]


def apply(say=lambda text: None):
    SAY[0] = say
    from pyatv.protocols.airplay import channels, player
    from pyatv.protocols.airplay.utils import decode_plist_body
    from pyatv.protocols.raop.protocols import airplayv2
    from pyatv.support.http import HttpResponse

    # 1) The event channel keeps the TV's playbackState and logs what it sends (first 6 messages, keys only).
    def handle_received(self):
        while self.buffer:
            try:
                request, _, self.buffer = self.parse_request(self.buffer)
                if request is None:
                    break
                plist = decode_plist_body(request.body) if request.body else None
                if isinstance(plist, dict) and isinstance(plist.get('params'), dict) and 'data' in plist['params']:
                    plist = decode_plist_body(plist['params']['data'])
                if ACTIVE['events'] < 6:
                    ACTIVE['events'] += 1
                    inner = plist.get('params') if isinstance(plist, dict) else None
                    say('event: %s' % (', '.join('%s=%s' % (k, str(plist[k])[:30]) for k in sorted(plist)[:8]) if isinstance(plist, dict) else type(plist).__name__))
                    if isinstance(inner, dict):   # the fields that carry the position (PC #137 did not show them yet): names only, no values of links
                        say('event params: %s' % ', '.join(sorted(str(k) for k in inner)[:12]))
                position, duration = event_progress(plist)
                if position is not None or duration is not None:
                    if position is not None:
                        ACTIVE['position'], ACTIVE['at'] = position, time.monotonic()
                    if duration is not None:
                        ACTIVE['duration'] = duration
                if isinstance(plist, dict) and (plist.get('type') == 'unhandledURL' or 'FCUP_Response_URL' in str(plist.get('request', ''))[:400]):
                    # The TV asks this sender to fetch a web link for it (PC #137, https .mp4). Answering it is not understood yet: remember it, log the shape (keys, no addresses).
                    ACTIVE['unhandled_url'] = True
                    request = plist.get('request')
                    say('event: unhandledURL, keys %s, request keys %s' % (','.join(sorted(str(k) for k in plist)[:10]), ','.join(sorted(str(k) for k in request)[:10]) if isinstance(request, dict) else type(request).__name__))
                state = event_state(plist)
                if state:
                    ACTIVE['state'] = state
                    ACTIVE['last'] = plist
                headers = {'Content-Length': '0', 'Audio-Latency': '0'}
                if 'Server' in request.headers:
                    headers['Server'] = request.headers['Server']
                if 'CSeq' in request.headers:
                    headers['CSeq'] = request.headers['CSeq']
                self.send(self.format_response(HttpResponse(request.protocol, request.version, 200, 'OK', headers, b'')))
            except Exception as error:
                say('event channel: %s' % type(error).__name__)
    channels.EventChannel.handle_received = handle_received

    # 2) The same session id in the SETUP and in every later request (the TV matches them), and the sender named like a current Apple device.
    async def send_command(self, data):
        headers = {'User-Agent': USER_AGENT, 'Content-Type': 'application/x-apple-binary-plist', 'X-Apple-ProtocolVersion': '1', 'X-Apple-Session-ID': SESSION_ID,
                   'X-Apple-StreamID': str(getattr(self, 'kodi_stream_id', '1')), 'CSeq': '1'}
        reply = await self.rtsp.connection.post('/command', headers=headers, body=command_body(data), allow_error=True)
        say('command %s answered %s' % (data.get('type'), reply.code))
        if reply.code >= 300:
            ACTIVE['command_error'] = '%s %s' % (data.get('type'), reply.code)
        return reply

    async def play_url(self, timing_server_port, url, position=0.0):
        reset()
        ACTIVE['protocol'] = self
        original_setup = self.rtsp.setup

        async def setup(body=None, **more):
            if isinstance(body, dict) and 'deviceID' in body:
                body = dict(body, sessionUUID=SESSION_ID, sessionCorrelationUUID=str(uuid4()).upper())
            return await original_setup(body=body, **more)
        self.rtsp.setup = setup
        try:
            await self._setup_base(timing_server_port)
        finally:
            self.rtsp.setup = original_setup
        await self.start_feedback()
        try:
            await self.rtsp.info()
        except Exception as error:
            say('info: %s' % type(error).__name__)
        await self.rtsp.record()
        reply = await self.rtsp.setup(body={'streams': [{'clientUUID': str(uuid4()).upper(), 'clientTypeUUID': 'A6B27562-B43A-4F2D-B75F-82391E250194',
                                                         'channelID': '36:CB:3F:E1:93:B0-RCS-1', 'controlType': 1, 'type': 130}]})
        info = decode_plist_body(reply.body) or {}
        streams = info.get('streams') or [{}]
        self.kodi_stream_id = streams[0].get('streamID', 1)
        say('stream set up: id %s' % self.kodi_stream_id)
        item = str(uuid4()).upper()
        for command in play_commands(url, position, item):
            await send_command(self, command)
        return None
    airplayv2.AirPlayV2.play_url = play_url
    airplayv2.AirPlayV2.send_command = send_command
    airplayv2.AirPlayV2.playbackState = lambda self: ACTIVE.get('state')

    # 3) The player waits for the TV's events, not for the playback-info poll.
    async def play(self, url, position=0):
        async with player.timing_server(self.rtsp) as server:
            await self.stream_protocol.play_url(server.port, url, position)
            began = asyncio.get_event_loop().time()
            started = False
            while True:
                state = ACTIVE.get('state')
                if state == 'playing':
                    started = True
                if state == 'stopped' and (started or asyncio.get_event_loop().time() - began > 3):
                    say('the TV reports stopped')
                    return
                if not started and asyncio.get_event_loop().time() - began > WAIT_SECONDS:
                    say('the TV never reported playing in %d s (last state %s)' % (WAIT_SECONDS, state))
                    return
                await asyncio.sleep(1.0)
    player.AirPlayPlayer.play_url = play
    return True


def scrub_path(position):
    """The AirPlay request that moves the video to `position` seconds (POST /scrub?position=..., what an iPhone sends a receiver to seek)."""
    return '/scrub?position=%.3f' % max(0.0, float(position))


async def seek(position):
    """Move the playing video to `position` seconds. True when the TV accepted it (the position shown jumps there at once); False when it refused or nothing plays.
    Which request a tvOS 26 TV takes for a seek in the queue flow is not proven: the answer code is logged so the PC log shows it."""
    protocol = ACTIVE.get('protocol')
    if protocol is None:
        return False
    headers = {'User-Agent': USER_AGENT, 'X-Apple-Session-ID': SESSION_ID, 'Content-Length': '0', 'CSeq': '1'}
    reply = await protocol.rtsp.connection.post(scrub_path(position), headers=headers, body=b'', allow_error=True)
    SAY[0]('seek answered %s' % reply.code)
    if reply.code >= 300:
        return False
    ACTIVE['position'], ACTIVE['at'] = float(position), time.monotonic()
    return True


async def remote(action):
    """pause / play / stop of the video that is playing, as queue messages (the remote control of pyatv does not reach this stream). Returns True when sent."""
    protocol = ACTIVE.get('protocol')
    if protocol is None:
        return False
    command = {'pause': {'type': 'setRate', 'rate': 0.0}, 'play': {'type': 'setRate', 'rate': 1.0}, 'stop': {'type': 'stop'}}.get(action)
    if command is None:
        return False
    await protocol.send_command(command)
    return True
