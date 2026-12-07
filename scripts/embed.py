import json,re
from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text(); data=json.loads(p.with_name('market.json').read_text()); payload=json.dumps(data,ensure_ascii=True).replace('<','\\u003c'); s,n=re.subn(r'const seed=.*?;const \$=',lambda m:'const seed='+payload+';const $=',s,count=1,flags=re.S); assert n==1;p.write_text(s)
