import json
g = json.load(open('gens.json'))['gens']
BASE = 'https://elevenlabsusercontent.com/database/workspace/7b4fe3a6bf44426a98da0b2e9ea701e0/content_generation/'
urls = {}
for f in ('voz_urls_parte1.txt', 'voz_urls_parte2.txt'):
    for line in open(f):
        if not line.strip(): continue
        n, gid, asset, sig = line.split()
        assert g[n] == gid, (n, gid, g[n])
        urls[int(n)] = f'{BASE}{asset}/{gid}/content.mp3?Expires=1796216400&KeyName=assets-cdn-key-1&Signature={sig}'
assert sorted(urls) == list(range(1, 65))
json.dump(urls, open('voz_urls.json', 'w'), indent=1)
print('ok', len(urls))
