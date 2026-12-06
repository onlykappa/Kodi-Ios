"""What is on the Wi-Fi? (owner, 2026-12-06: log every TV and speaker the phone can see, so AirPlay to the Samsung TV can be built from what the logs show.)
Two plain questions, each asked once and answered in about three seconds; the answers go to the log only, nothing is stored or sent anywhere:
  SSDP  (UPnP): one multicast search; every answer's description page is read for its name, maker and model (Samsung, LG, Sony and most renderers answer this).
  mDNS  (Bonjour): one multicast query for AirPlay, Google Cast, Samsung SmartThings-style and general service names; names, ports and a few TXT keys are logged.
A phone that blocks multicast to apps (iOS asks for an entitlement) logs that instead: `network scan: ... refused`. Addresses outside the home network are ignored."""
import ipaddress
import re
import socket
import struct
import time
import urllib.request

SSDP = ('239.255.255.250', 1900)
MDNS = ('224.0.0.251', 5353)
SERVICES = ('_airplay._tcp.local', '_raop._tcp.local', '_googlecast._tcp.local', '_spotify-connect._tcp.local', '_samsungmsf._tcp.local', '_smartthings._tcp.local',
            '_dlna._tcp.local', '_mediaremotetv._tcp.local', '_services._dns-sd._udp.local')
MAX_DEVICES = 40


def private(address):
    try:
        ip = ipaddress.ip_address(address)
        return ip.is_private and not ip.is_loopback and not ip.is_link_local
    except ValueError:
        return False


def ssdp_request(target='ssdp:all', wait=2):
    return ('M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: "ssdp:discover"\r\nMX: %d\r\nST: %s\r\n\r\n' % (wait, target)).encode()


def parse_ssdp(data):
    """{'location','server','st','usn'} of one SSDP answer (header names are case-insensitive); {} when it is not one."""
    text = data.decode('utf-8', 'replace')
    if not text.upper().startswith(('HTTP/1.1 200', 'NOTIFY')):
        return {}
    out = {}
    for line in text.split('\r\n')[1:]:
        name, _, value = line.partition(':')
        if name.strip().lower() in ('location', 'server', 'st', 'usn', 'nt'):
            out[name.strip().lower()] = value.strip()[:200]
    return out


def description(location, fetch=None, timeout=2):
    """(name, maker, model, type) from a UPnP description page, or empties. Only a home-network address is read, at most 64 KB."""
    host = re.match(r'https?://([^/:]+)', location or '')
    if not host or not private(host.group(1)):
        return '', '', '', ''
    try:
        body = (fetch or (lambda url: urllib.request.urlopen(url, timeout=timeout).read(65536)))(location).decode('utf-8', 'replace')
    except Exception:
        return '', '', '', ''
    pick = lambda tag: (re.search(r'<%s>([^<]{0,80})</%s>' % (tag, tag), body) or [None, ''])[1].strip()
    return pick('friendlyName'), pick('manufacturer'), pick('modelName'), pick('deviceType').rsplit(':', 2)[-2] if pick('deviceType').count(':') >= 2 else pick('deviceType')


def dns_query(name):
    """One mDNS question (PTR, wanting a unicast answer) for a service name."""
    labels = b''.join(bytes([len(p)]) + p.encode() for p in name.split('.') if p)
    return struct.pack('>HHHHHH', 0, 0, 1, 0, 0, 0) + labels + b'\x00' + struct.pack('>HH', 12, 0x8001)


def _name(data, at):
    parts, jumped, end = [], False, None
    for _ in range(40):
        if at >= len(data):
            break
        length = data[at]
        if length == 0:
            at += 1
            break
        if length & 0xC0 == 0xC0:
            if not jumped:
                end = at + 2
            at, jumped = ((length & 0x3F) << 8) | data[at + 1], True
            continue
        parts.append(data[at + 1:at + 1 + length].decode('utf-8', 'replace'))
        at += 1 + length
    return '.'.join(parts), (end if jumped else at)


def parse_mdns(data):
    """[(type, name, value)] from an mDNS answer: PTR names, SRV 'port', A addresses and TXT keys (values are kept for model, manufacturer and name keys only)."""
    out = []
    try:
        _, flags, qd, an, ns, ar = struct.unpack('>HHHHHH', data[:12])
        at = 12
        for _ in range(qd):
            _, at = _name(data, at)
            at += 4
        for _ in range(an + ns + ar):
            name, at = _name(data, at)
            kind, _, _, length = struct.unpack('>HHIH', data[at:at + 10])
            at += 10
            body = data[at:at + length]
            if kind == 12:
                out.append(('PTR', name, _name(data, at)[0]))
            elif kind == 33 and length >= 6:
                out.append(('SRV', name, '%d %s' % (struct.unpack('>H', body[4:6])[0], _name(data, at + 6)[0])))
            elif kind == 1 and length == 4:
                out.append(('A', name, socket.inet_ntoa(body)))
            elif kind == 16:
                pairs, i = [], 0
                while i < len(body):
                    size = body[i]
                    pairs.append(body[i + 1:i + 1 + size].decode('utf-8', 'replace'))
                    i += 1 + size
                keep = [p for p in pairs if p.split('=')[0].lower() in ('model', 'manufacturer', 'fn', 'md', 'am', 'name', 'deviceid', 'features', 'srcvers', 'ver')]
                out.append(('TXT', name, ' '.join(keep)[:160]))
            at += length
    except (struct.error, IndexError):
        pass
    return out


def _listen(sock, seconds, clock=time.monotonic):
    end = clock() + seconds
    while clock() < end:
        sock.settimeout(max(0.05, end - clock()))
        try:
            yield sock.recvfrom(8192)
        except socket.timeout:
            return
        except OSError:
            return


def scan(log, seconds=3, fetch=None, socket_factory=socket.socket):
    """Ask once; log what answers. Never raises."""
    began = time.monotonic()
    seen = {}
    try:
        s = socket_factory(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
        try:
            for target in ('ssdp:all', 'urn:schemas-upnp-org:device:MediaRenderer:1', 'urn:samsung.com:device:RemoteControlReceiver:1'):
                s.sendto(ssdp_request(target), SSDP)
            for data, (ip, _) in _listen(s, seconds):
                if private(ip) and len(seen) < MAX_DEVICES:
                    reply = parse_ssdp(data)
                    if reply:
                        seen.setdefault(ip, {'locations': set(), 'st': set()})
                        seen[ip]['locations'].add(reply.get('location', ''))
                        seen[ip]['st'].add(reply.get('st') or reply.get('nt') or '')
                        seen[ip]['server'] = reply.get('server', '')
        finally:
            s.close()
    except OSError as error:
        log('network scan: SSDP refused (%s)' % (error.strerror or type(error).__name__))
    log('network scan: SSDP %d device%s answered in %.1f s' % (len(seen), '' if len(seen) == 1 else 's', time.monotonic() - began))
    for ip, info in sorted(seen.items()):
        name = maker = model = kind = ''
        for location in sorted(info['locations']):
            name, maker, model, kind = description(location, fetch)
            if name or model:
                break
        log('network device: ssdp ip=%s name=%s maker=%s model=%s type=%s server=%s st=%s' % (ip, name or '-', maker or '-', model or '-', kind or '-', info.get('server') or '-',
                                                                                        ','.join(sorted(x.rsplit(':', 2)[-2] if x.count(':') >= 2 else x for x in info['st'] if x))[:120] or '-'))
    began = time.monotonic()
    found = 0
    try:
        s = socket_factory(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 255)
        try:
            for name in SERVICES:
                s.sendto(dns_query(name), MDNS)
            for data, (ip, _) in _listen(s, seconds):
                if not private(ip):
                    continue
                for kind, name, value in parse_mdns(data):
                    found += 1
                    if found <= 120:
                        log('network device: mdns ip=%s %s %s %s' % (ip, kind, name[:90], value))
        finally:
            s.close()
    except OSError as error:
        log('network scan: mDNS refused (%s)' % (error.strerror or type(error).__name__))
    log('network scan: mDNS %d records in %.1f s' % (found, time.monotonic() - began))
