"""Make the Credits page use the Discography wording (first letter capitalised)."""
import re, json, html

def norm(t):
    t = html.unescape(re.sub('<[^>]+>', '', t)).replace('’', "'").replace('‘', "'").lower()
    return re.sub(r'\s+', ' ', t).strip()

def sync(credits, disco):
    data = json.loads(re.search(r'const all = (\[.*?\]);', disco, re.S).group(1))
    roles = {norm(x['title']): x['role'] for x in data}
    missing = []
    def fix(m):
        li = m.group(0)
        em = re.search(r'<em>(.*?)</em>', li)
        if not em: return li
        t = norm(em.group(1))
        role = roles.get(t) or next((r for k, r in roles.items() if t.startswith(k) or k.startswith(t)), None)
        if role is None:
            missing.append(t); return li
        role = html.escape(role[:1].upper() + role[1:], quote=False)
        return re.sub(r'(<br><span class="mut" style="font-size:16px">).*?(</span></span></li>)', lambda mm: mm.group(1) + role + mm.group(2), li, count=1, flags=re.S)
    out = re.sub(r'<li [^>]*>.*?</li>', fix, credits, flags=re.S)
    return out, missing
