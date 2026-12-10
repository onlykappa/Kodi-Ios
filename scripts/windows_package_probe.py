"""Native Windows: build the portable TEST package, unzip it somewhere new and start it.

Evidence class: native Windows Kodi, real pinned payload, no accounts/media. The zip is uploaded by
the workflow for the owner to test; this script never publishes anything itself.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import xml.etree.ElementTree as ET
import zipfile
from windows_initialize import ROOT, ID
from windows_runtime_probe import download, rpc, wait_for
from windows_payload import build
import windows_package as pack


def main():
    if os.name != 'nt':
        raise RuntimeError('Requires native Windows')
    work = Path(os.environ['RUNNER_TEMP']) / 'windows-package-probe';work.mkdir()
    out = Path(os.environ['RUNNER_TEMP']) / 'windows-package-out';out.mkdir(exist_ok=True)   # outside the checkout: the builder refuses to write inside it
    evidence = ROOT / 'windows-package-evidence';evidence.mkdir(exist_ok=True)
    result = {'evidence': 'native Windows Kodi; real pinned payload; portable test package', 'passed': False}
    process = None
    try:
        spec = json.loads((ROOT / 'migration/windows/foundation.json').read_text(encoding='utf-8'))
        installer = work / 'kodi.exe';download(spec, installer)
        install = work / 'Kodi'
        subprocess.run([str(installer), '/S', '/D=' + str(install)], check=True, timeout=180)
        payload = build(work / 'payload')
        target, digest, count = pack.build(install, payload, out)
        result.update(zip=target.name, sha256=digest, files=count, bytes=target.stat().st_size)
        # What the owner will do: unzip into a new folder and start it.
        run = work / 'unzipped'
        with zipfile.ZipFile(target) as archive:
            archive.extractall(run)
        home = run / pack.NAME
        settings = home / 'portable_data/userdata/guisettings.xml';tree = ET.parse(settings)
        for key, value in [('services.webserver', 'true'), ('services.webserverport', '18765'),
                           ('services.webserverauthentication', 'false'), ('videoscreen.screenmode', 'WINDOW')]:
            ET.SubElement(tree.getroot(), 'setting', id=key).text = value   # test copy only, not the zip
        tree.write(settings, encoding='utf-8', xml_declaration=True)
        process = subprocess.Popen([str(home / 'kodi.exe'), '-p'], cwd=home)
        result['started'] = wait_for(lambda: rpc('Application.GetProperties', {'properties': ['version']}), process)
        wait_for(lambda: json.loads((home / 'portable_data/userdata/addon_data' / ID / 'workers.json').read_text(encoding='utf-8')), process, 120)
        time.sleep(20)
        rpc('Application.Quit');process.wait(timeout=45)
        result['exit'] = process.returncode
        result['passed'] = True
    except Exception as error:
        result['error'] = type(error).__name__ + ': ' + str(error)
    finally:
        if process is not None and process.poll() is None:
            process.terminate();process.wait(timeout=30)
        (evidence / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
        print(json.dumps(result, indent=2))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
