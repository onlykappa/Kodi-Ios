"""Non-destructive profile-data migration for the new skin identity.

Activation is deliberately separate: the currently pinned native executable still
recognises only the original skin ID. The caller must switch only after a matching
native build and packaged skin have been validated.
"""
import os
import shutil
import tempfile
from pathlib import Path

LEGACY_ID = 'skin.arctic.fuse.3'
SKIN_ID = 'Kodi.ios.Reimagined'


def copy_preferences(profile):
 """Copy missing legacy skin data; never delete or overwrite either profile's data.

 A completed file is linked into place atomically. Repeating after interruption
 fills missing files and preserves files the new skin has already changed.
 """
 profile = Path(profile)
 pairs = [(profile/'addon_data'/LEGACY_ID, profile/'addon_data'/SKIN_ID),
          (profile/'addon_data/script.skinvariables/nodes'/LEGACY_ID,
           profile/'addon_data/script.skinvariables/nodes'/SKIN_ID)]
 copied = []
 for source, target in pairs:
  if any(p.is_symlink() for p in (profile, *source.parents, source, *target.parents, target)):
   raise ValueError('Symlink in skin preference path')
  if not source.exists():
   continue
  if not source.is_dir():
   raise ValueError('Skin preferences are not a directory')
  for entry in sorted(source.rglob('*')):
   if entry.is_symlink():
    raise ValueError('Symlink in skin preferences')
   relative = entry.relative_to(source)
   dest = target/relative
   if any(p.is_symlink() for p in (dest, *dest.parents)):
    raise ValueError('Symlink in destination')
   if entry.is_dir():
    dest.mkdir(parents=True, exist_ok=True)
    continue
   if not entry.is_file():
    raise ValueError('Unsupported skin preference file')
   dest.parent.mkdir(parents=True, exist_ok=True)
   if dest.exists():
    continue
   fd, temp = tempfile.mkstemp(prefix='.skin-migrate-', dir=dest.parent)
   try:
    with os.fdopen(fd, 'wb') as out, entry.open('rb') as inp:
     shutil.copyfileobj(inp, out)
     out.flush(); os.fsync(out.fileno())
    try:
     os.link(temp, dest)
     copied.append(str(dest.relative_to(profile)))
    except FileExistsError:
     pass
   finally:
    os.unlink(temp)
 # Skin Variables also stores view-type choices in one file outside its nodes tree.
 source=profile/'addon_data/script.skinvariables'/(LEGACY_ID+'-viewtypes.json')
 dest=source.with_name(SKIN_ID+'-viewtypes.json')
 if any(p.is_symlink() for p in (source,dest,*source.parents)):
  raise ValueError('Symlink in skin view preferences')
 if source.is_file() and not dest.exists():
  fd,temp=tempfile.mkstemp(prefix='.skin-migrate-',dir=dest.parent)
  try:
   with os.fdopen(fd,'wb') as out,source.open('rb') as inp:
    shutil.copyfileobj(inp,out);out.flush();os.fsync(out.fileno())
   try:os.link(temp,dest);copied.append(str(dest.relative_to(profile)))
   except FileExistsError:pass
  finally:os.unlink(temp)
 return copied
