"""Headshots for the best retired players, saved small to assets/legends/<slug>.webp. Runs in GitHub Actions.
Kept apart from assets/players so the NBA Eras game is unaffected."""
import hashlib, io, json, os, time, urllib.request
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load = lambda f: json.load(open(os.path.join(R, 'data', f)))
career, ids = load('career-real.json'), load('nba-ids.json')
current = {p['id'] for p in load('players-2026.json')['players']}
have = {f.rsplit('.', 1)[0] for f in os.listdir(os.path.join(R, 'assets/players'))}

def score(rows):   # best five seasons since 1973-74 of points + rebounds + assists (+ steals and blocks)
    v = sorted((sum((x[i] or 0) for i in (4, 5, 6, 7, 8)) for x in rows if x[0] >= 1973 and x[2] >= 40), reverse=True)[:5]
    return sum(v) / 5 if len(v) >= 3 else 0

want = [i for i in career if i not in current and i not in have and i in ids and score(career[i]) > 0]
want = sorted(want, key=lambda i: -score(career[i]))[:220]
out = os.path.join(R, 'assets/legends'); os.makedirs(out, exist_ok=True)
seen, ok, miss = {}, 0, []
for i in want:
    path = os.path.join(out, i + '.webp')
    if os.path.exists(path): continue
    try:
        req = urllib.request.Request('https://cdn.nba.com/headshots/nba/latest/1040x760/%d.png' % int(ids[i]),
                                     headers={'User-Agent': 'Mozilla/5.0', 'Referer': 'https://www.nba.com/'})
        data = urllib.request.urlopen(req, timeout=30).read()
        h = hashlib.md5(data).hexdigest()
        if h in seen:   # the same picture twice means it is the blank silhouette
            miss.append(i); miss.append(seen[h])
            old = os.path.join(out, seen[h] + '.webp')
            if os.path.exists(old): os.remove(old)
            continue
        seen[h] = i
        im = Image.open(io.BytesIO(data)).convert('RGBA')
        im.resize((round(im.width * 300 / im.height), 300), Image.LANCZOS).save(path, 'WEBP', quality=80)
        ok += 1
    except Exception as e:
        miss.append(i); print('no photo', i, e)
    time.sleep(0.2)
print('wanted', len(want), 'saved', ok, 'missing', len(set(miss)))
print('missing:', ', '.join(sorted(set(miss))))
