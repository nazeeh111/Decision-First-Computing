"""Check the finished PDF structure and principal claims. Requires pypdf."""
from pathlib import Path
import json,re,sys
from pypdf import PdfReader
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from common import init,save_json,sha
init()
path=Path('output/pdf/decision-first.pdf')
reader=PdfReader(path)
assert len(reader.pages)==29 and reader.metadata.title.startswith('Decision-First Computing')
links=[]; texts=[]; fonts=set()
for i,page in enumerate(reader.pages,1):
    t=page.extract_text()
    texts.append(t)
    assert len(t)>1400 and 'Decision-First Computing' in t,i
    assert '??' not in t and 'Pending' not in t
    if 2<=i<=28:
        assert re.search(rf'\b{i-1:02d}\s+\w',t),i
    for item in page.get('/Annots',[]).get_object() if '/Annots' in page else []:
        a=item.get_object()
        uri=a.get('/A',{}).get_object().get('/URI') if '/A' in a else None
        if uri:
            assert uri.startswith('https://'),(i,uri)
            links.append(uri)
    assert 595<page.mediabox.width<596 and 841<page.mediabox.height<842
    for key,f in page['/Resources']['/Font'].items():
        fp=f.get_object()
        fonts.add(str(fp['/BaseFont']))
        for d in fp['/DescendantFonts'] if '/DescendantFonts' in fp else [f]:
            descriptor=d.get_object()['/FontDescriptor']
            assert any(k in descriptor for k in ('/FontFile','/FontFile2','/FontFile3'))
assert len(set(links))>=30
t=' '.join(' '.join(texts).split())
for token in ['32.60','112.03','2,557','11.74','44.73','12.52','44 bits','38.49','3,712','9,741,356,627,918','11,454,472,328,695','Compact pair','9.12',
              '8.91','9.07','A synchronous source','Selected references','No physical power']:
    assert token in t,token
assert len(list(Path('paper/figures').glob('*.pdf')))==12
r=dict(status='PASS',pages=len(texts),page_chars=list(map(len,texts)),https_links=len(links),
       embedded_fonts=len(fonts),sha256=sha(path),pdf_source=sha('paper/main.tex'))
save_json('results/paper.json',r)
print('PDF verified',r)
