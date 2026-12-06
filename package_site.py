"""Package public output only; source/configuration files stay out of the web root."""
from pathlib import Path
import shutil
R=Path(__file__).resolve().parent;D=R/'public'
if D.exists():shutil.rmtree(D)
D.mkdir()
for pattern in ('*.html','*.css','app.js','sitemap.xml','robots.txt','favicon.ico'):
 for p in R.glob(pattern):shutil.copy2(p,D/p.name)
shutil.copytree(R/'assets',D/'assets')
print('Packaged public website.')
