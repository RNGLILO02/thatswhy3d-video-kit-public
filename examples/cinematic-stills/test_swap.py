"""Prove a dropped-in PNG replaces a fallback, and a copy of the fallback does not."""
from sources import *
from tempfile import TemporaryDirectory
import shutil
from PIL import Image
from unittest.mock import patch
import build

def as_png(src, dest):
    src, dest = Path(src), Path(dest)
    if src.suffix.lower() == '.png':
        shutil.copyfile(src, dest)
    else:
        Image.open(src).save(dest, 'PNG')

def shot_file(shot):
    png = ROOT / shot['filename']
    if png.is_file():
        return png
    jpg = png.with_suffix('.jpg')
    if jpg.is_file():
        return jpg
    raise SystemExit(f'missing {png.name}. Run python3 scripts/upscale-stills.py')

(HERE / '.tmp').mkdir(exist_ok=True)
with TemporaryDirectory(dir=HERE / '.tmp') as tmp:
    os.environ['STILLS_DIR'] = tmp
    target = Path(tmp) / Path(SPEC['shots'][12]['filename']).name
    as_png(shot_file(SPEC['shots'][11]), target)
    test = resolve()[12:]
    report(test)
    assert not test[0]['fallback'] and test[0]['kind'] == 'AI' and not test[0]['reason']
    assert all(s['fallback'] for s in test[1:])
    hold = HERE / 'placeholders' / 'swap-reference.png'
    hold.parent.mkdir(exist_ok=True)
    Image.new('RGB', (24, 24), (3, 7, 11)).save(hold)
    saved = dict(TEMP)
    TEMP['S13'] = (str(hold.relative_to(ROOT)), 'photo')
    try:
        shutil.copyfile(hold, target)
        copied = resolve()[12]
        assert copied['fallback'] and 'copy' in copied['reason']
        report([copied])
    finally:
        TEMP.clear()
        TEMP.update(saved)
        if hold.exists():
            hold.unlink()
    for plate in SPEC['shots'][12:]:
        as_png(shot_file(SPEC['shots'][11]), Path(tmp) / Path(plate['filename']).name)
    preferred = resolve()[12:]
    assert all(not x['fallback'] and x['kind'] == 'AI' and not x['reason'] for x in preferred)
    report(preferred)
    base = json.loads((HERE / 'edit.json').read_text())
    # Stand-in supplied photographs with credit sidecars, in the scratch folder.
    supplied = {}
    for key, lic in (('S13', 'Public domain'), ('S14', 'CC BY-SA 3.0')):
        photo = Path(tmp) / Path(TEMP[key][0]).name
        Image.new('RGB', (24, 24), (9, 9, 9)).save(photo, 'PNG' if photo.suffix == '.png' else 'JPEG')
        photo.with_name(photo.stem + '.credit.json').write_text(json.dumps(
            {'creator': 'Test Creator', 'source_url': 'https://example.org/' + key, 'license': lic}))
        supplied[key] = str(photo)
    with patch.object(build, 'HERE', Path(tmp)):
        (Path(tmp) / 'qa').mkdir()
        for state in range(16):
            choices = []
            for j, s in enumerate(preferred):
                path, kind = TEMP[s['id']]
                path = supplied.get(s['id'], path)
                choices.append(s if state & (1 << j) else dict(s, source=path, kind=kind, fallback=True, placeholder=False))
            block = build.credits(base[:12] + choices)
            txt = (Path(tmp) / 'qa' / 'credits.txt').read_text()
            for i, marker in enumerate(('Public domain', 'CC BY-SA 3.0')):
                assert (marker in block) == (marker in txt) == choices[i]['fallback']
            assert ('id="led"' in build.art(14, choices[1])) == choices[1]['fallback']
            assert ('class="shine"' in build.art(16, choices[3])) == choices[3]['fallback']
        # A placeholder never claims a license.
        held = [dict(s, source=str(placeholder(s['id'])), kind='placeholder', fallback=True, placeholder=True)
                for s in preferred[:2]] + preferred[2:]
        block = build.credits(base[:12] + held)
        assert 'Public domain' not in block and 'CC BY' not in block
        # A supplied photograph without a sidecar stops the build with a clear message.
        Path(supplied['S14']).with_name(Path(supplied['S14']).stem + '.credit.json').unlink()
        bare = [preferred[0], dict(preferred[1], source=supplied['S14'], kind='photo', fallback=True, placeholder=False)] + preferred[2:]
        try:
            build.credits(base[:12] + bare)
        except SystemExit as exc:
            assert 'credit.json is missing' in str(exc), exc
        else:
            raise AssertionError('missing sidecar was accepted')
        # ...and it stops before any plate, edit.json, film or credits file is written.
        film = Path(tmp) / 'film'
        def no_write(*a, **k):
            raise AssertionError('prepare() ran before the credits were validated')
        with patch.object(build, 'resolve', lambda: base[:12] + bare), patch.object(build, 'FILM', film), \
                patch.object(build, 'prepare', no_write):
            try:
                build.build()
            except SystemExit as exc:
                assert 'credit.json is missing' in str(exc), exc
            else:
                raise AssertionError('build accepted a photo without a sidecar')
        assert not film.exists() and not (Path(tmp) / 'edit.json').exists()
        # A malformed sidecar is rejected the same way.
        Path(supplied['S14']).with_name(Path(supplied['S14']).stem + '.credit.json').write_text(json.dumps(
            {'creator': {'name': 'x'}, 'source_url': 'https://', 'license': 'CC BY 4.0'}))
        try:
            build.credits(base[:12] + bare)
        except SystemExit as exc:
            assert 'nonblank string' in str(exc), exc
        else:
            raise AssertionError('malformed sidecar was accepted')
    print('All 16 mixed source/credit states passed; placeholders claim no license; missing or malformed sidecars fail before any output.')
assert not Path(tmp).exists()
print('Swap test passed. Scratch directory removed.')
