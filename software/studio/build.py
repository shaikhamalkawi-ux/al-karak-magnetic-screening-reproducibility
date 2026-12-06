from pathlib import Path
r=Path(__file__).resolve().parent
s=(r/'shell.html').read_text().replace('/* ENGINE_PAYLOAD */',(r/'engines.js').read_text()).replace('/* UI_PAYLOAD */',(r/'ui.js').read_text())
(r.parents[1]/'docs/index.html').write_text(s,encoding='utf-8')
