"""Download the five pinned subtitle fonts (migration/subtitle-fonts/source-lock.json), verifying every byte, into OUT/Fonts (the numbered .ttf files) and OUT/licenses (their SIL
Open Font License texts). Third-party files fall back to the kept copy (source_mirror) when the upstream address fails. Used by the IPA build: build_customized_ipa --fonts OUT."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / 'migration/subtitle-fonts/source-lock.json'
sys.path.insert(0, str(Path(__file__).resolve().parent))


def run(out, lock=None, get=None, mirror=None):
    import fetch_elementum_inputs as fe
    lock = lock or json.loads(LOCK.read_text())
    get = get or fe.fetch
    mirror = mirror if mirror is not None else (fe.fetch if get is fe.fetch else None)
    fonts, licenses = Path(out) / 'Fonts', Path(out) / 'licenses'
    fonts.mkdir(parents=True, exist_ok=True)
    licenses.mkdir(parents=True, exist_ok=True)
    names = []
    for item in lock['fonts']:
        (fonts / item['file']).write_bytes(fe.verified(get, item['url'], item['sha256'], item['name'] + ' font', mirror))
        (licenses / (item['file'].rsplit('.', 1)[0] + '-OFL.txt')).write_bytes(fe.verified(get, item['license_url'], item['license_sha256'], item['name'] + ' licence', mirror))
        names.append(item['file'])
    return {'fonts': names}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('out', type=Path)
    print(json.dumps(run(parser.parse_args().out)))
