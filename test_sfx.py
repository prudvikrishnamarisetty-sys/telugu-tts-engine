import urllib.request, urllib.parse, re

def search_sfx(query):
    try:
        url = 'https://www.myinstants.com/en/search/?name=' + urllib.parse.quote(query)
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        html = urllib.request.urlopen(req).read().decode('utf-8')
        match = re.search(r'onclick="play\(\'(.*?\.mp3)\'\)', html)
        if match:
            return 'https://www.myinstants.com' + match.group(1)
        return None
    except Exception as e:
        return str(e)

print("Phone ring:", search_sfx("phone ring"))
print("Door knock:", search_sfx("door knock"))
