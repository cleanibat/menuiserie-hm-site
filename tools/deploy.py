#!/usr/bin/env python3
"""Envoie dist/ sur l'hébergement OVH de menuiserie-hm.be en SFTP (ce serveur ne gère pas le FTP chiffré).

Seuls les fichiers modifiés partent. Un fichier n'est supprimé du serveur que s'il venait d'un envoi précédent.
Variables : FTP_SERVER, FTP_USERNAME, FTP_PASSWORD, et CRM_CONFIG (facultatif, déposé hors du dossier public).
"""
import hashlib, io, json, os, posixpath
import paramiko

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, 'dist')
WWW, MANIFEST = 'www', '.deploy-manifest.json'

local = {}
for d, _, files in os.walk(DIST):
    for f in files:
        if f == '.DS_Store': continue
        p = os.path.join(d, f)
        local[os.path.relpath(p, DIST).replace(os.sep, '/')] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
assert 'index.html' in local and 'contact.php' in local, 'dist/ incomplet : lancer build.py'

c = paramiko.SSHClient()
c.load_host_keys(os.path.join(ROOT, 'tools/ovh_known_hosts'))
c.connect(os.environ['FTP_SERVER'], 22, os.environ['FTP_USERNAME'], os.environ['FTP_PASSWORD'].strip(),
          look_for_keys=False, allow_agent=False, timeout=30)
s = c.open_sftp()

def put(data, path, mode):
    tmp = path + '.envoi'
    with s.open(tmp, 'wb') as fh:
        fh.set_pipelined(True); fh.write(data)
    s.chmod(tmp, mode); s.posix_rename(tmp, path)

try: old = json.loads(s.open(MANIFEST).read())
except FileNotFoundError: old = {}

if os.environ.get('CRM_CONFIG'):
    put(os.environ['CRM_CONFIG'].encode(), 'agence_menuiserie-hm.json', 0o600); print('Réglages CRM déposés hors du dossier public')

made = set()
def mkdirs(d):
    if not d or d in made: return
    mkdirs(posixpath.dirname(d))
    try: s.stat(f'{WWW}/{d}')
    except FileNotFoundError: s.mkdir(f'{WWW}/{d}', 0o755)
    made.add(d)

todo = [f for f, h in local.items() if old.get(f) != h]
todo.sort(key=lambda f: (f.endswith('.html') or f == '.htaccess', f))  # images et styles avant les pages
for f in todo:
    mkdirs(posixpath.dirname(f)); put(open(os.path.join(DIST, f), 'rb').read(), f'{WWW}/{f}', 0o644)
gone = [f for f in old if f not in local]
for f in gone:
    try: s.remove(f'{WWW}/{f}')
    except FileNotFoundError: pass
put(json.dumps(local).encode(), MANIFEST, 0o600)
c.close()
print(f'{len(todo)} fichiers envoyés, {len(gone)} supprimés, {len(local)} au total')
