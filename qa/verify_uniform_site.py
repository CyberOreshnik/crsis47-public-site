from pathlib import Path
import json,hashlib,re,importlib.util,copy,sys
sys.path.insert(0,str(Path.cwd()))
root=Path('site');m=json.loads((root/'uniform-manifest.json').read_text(encoding='utf8'))
cat=json.loads(Path('uniform/catalog.json').read_text(encoding='utf8'))
langs=m['languages'];assert len(langs)==14 and len(set(langs))==14
for name,digest in m['files'].items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
for group in ['books','cases']:
 assert len({i['id'] for i in cat[group]})==len(cat[group])
 assert len({i['slug'] for i in cat[group]})==len(cat[group])
for lang in langs:
 prefix='' if lang=='en' else lang+'/'
 for route in ['','books/','case-studies/','research/','about/','contact/','updates/','glossary.html']:
  p=root/prefix/(route if route.endswith('.html') else route+'index.html');text=p.read_text(encoding='utf8')
  assert f'lang="{lang}"' in text and 'uniform/site.css' in text and 'shield.png' in text,p
  assert 'language-menu' in text and 'CRSIS-47' in text,p
  assert not re.search(r'<script[^>]*_next',text),p
 glossary=(root/prefix/'glossary.html').read_text(encoding='utf8')
 for fixed in ['Time to Confident Detection','People, Governance, Data, Technology','T+0','MALICIOUS']:assert fixed in glossary,(lang,fixed)
 assert re.search(r'(?:80\s*%|%\s*80)',glossary),(lang,'80 percent threshold')
 if lang!='en':
  translations=json.loads(Path(f'uniform/translations/{lang}.json').read_text(encoding='utf8'))
  expected=json.loads(Path('uniform/strings.json').read_text(encoding='utf8'))
  assert set(expected)<=set(translations),(lang,'missing translation')
  assert all(translations[s].strip() for s in expected)
 for b in cat['books']:assert (root/prefix/'books'/b['slug']/'index.html').is_file()
 for c in cat['cases']:assert (root/prefix/'case-studies'/c['slug']/'index.html').is_file()
spec=importlib.util.spec_from_file_location('generator','generate_uniform_site.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
for collection,route,idval in [('cases','case-studies/','012'),('books','books/','06')]:
 sample=copy.deepcopy(g.CAT[collection][-1]);sample['id']=idval;sample['slug']='future-catalog-route-check';sample.pop('direct_purchase',None);g.CAT[collection].append(sample)
 assert route+sample['slug']+'/' in g.routes()
 assert sample['slug'] in g.collection('books' if collection=='books' else 'case-studies','en',True)
 assert g.page(route+sample['slug']+'/','en')
 if collection=='cases':
  sample['purchase_url']='https://payhip.com/b/wym8f';sample['price_usd']=11
  assert '$11' in g.detail_case(sample,'en')
 index=g.make_index(g.CAT,'en',g.T,g.loc,g.localize,(g.U/'glossary_body.html').read_text(encoding='utf8'))
 assert any(sample['slug'] in d['url'] for d in index['documents'])
 g.CAT[collection].pop()
# Case 008 is a regular numbered edition with cover, title and purchase action linked to Payhip.
case008=next(c for c in cat['cases'] if c['id']=='008')
assert case008['purchase_url']=='https://payhip.com/b/eRifm' and case008['price_usd']==5
assert case008['direct_purchase'] and case008['cover']=='uniform/case008.webp'
assert g.casecard(case008,'en').count('href="https://payhip.com/b/eRifm"')==3
for lang in langs:
 prefix='' if lang=='en' else lang+'/'
 for route in ['','case-studies/']:
  content=(root/prefix/(route+'index.html')).read_text(encoding='utf8')
  assert content.count('href="https://payhip.com/b/eRifm"')==3,(lang,route)
  assert '/crsis47-public-site/uniform/case008.webp' in content,(lang,route)
  assert content.count('<span class="case-number-tab" aria-hidden="true">008</span>')==1,(lang,route)
 detail=(root/prefix/'case-studies/008-japan-fugaku/index.html').read_text(encoding='utf8')
 assert 'case008-thumbnail' not in detail and 'case-number-tab' not in detail,lang
# CS009 is a direct-purchase, numbered, licensed artwork edition.
case009=next(c for c in cat['cases'] if c['id']=='009')
assert case009['purchase_url']=='https://payhip.com/b/K9hyW' and case009['price_usd']==5
assert case009['direct_purchase'] and case009['cover']=='uniform/case009.webp'
assert g.casecard(case009,'en').count('href="https://payhip.com/b/K9hyW"')==3
for lang in langs:
 prefix='' if lang=='en' else lang+'/'
 for route in ['','case-studies/']:
  content=(root/prefix/(route+'index.html')).read_text(encoding='utf8')
  assert content.count('href="https://payhip.com/b/K9hyW"')==3,(lang,route)
  assert '/crsis47-public-site/uniform/case009.webp' in content,(lang,route)
  # 4 numbered regular cases, then an unnumbered special edition; 009, 010 and 011 follow.
  sequence=['https://payhip.com/b/V1Rc2','https://payhip.com/b/hq10s',
            'https://payhip.com/b/AnwVg','https://payhip.com/b/8FWvs',
            'https://payhip.com/b/Ctcid','https://payhip.com/b/eRifm',
            'https://payhip.com/b/1ksZg','https://payhip.com/b/K9hyW','https://payhip.com/b/58Fuo','https://payhip.com/b/xJnF0']
  positions=[content.index(url) for url in sequence]
  assert positions==sorted(positions),(lang,route,'editorial order')
  for field in ['source_url','license_url']:assert case009['photo_credit'][field] in content,(lang,route,field)
 detail=(root/prefix/'case-studies/009-when-the-cloud-goes-dark/index.html').read_text(encoding='utf8')
 assert 'https://payhip.com/b/K9hyW' in detail
 for field in ['source_url','license_url']:assert case009['photo_credit'][field] in detail,(lang,field)
# CS010 and CS011 are released numbered editions.
case011=next(c for c in cat['cases'] if c['id']=='011')
assert case011['purchase_url']=='https://payhip.com/b/xJnF0' and case011['price_usd']==5
assert case011['direct_purchase'] and case011['cover']=='uniform/case011.webp'
case010=next(c for c in cat['cases'] if c['id']=='010')
assert case010['purchase_url']=='https://payhip.com/b/58Fuo' and case010['price_usd']==5
assert case010['direct_purchase'] and case010['cover']=='uniform/case010.webp'
assert [c['id'] for c in cat['cases']][-3:]==['009','010','011']
for lang in langs:
 prefix='' if lang=='en' else lang+'/'
 for route in ['','case-studies/']:
  content=(root/prefix/(route+'index.html')).read_text(encoding='utf8')
  assert content.count('href="https://payhip.com/b/58Fuo"')==3,(lang,route)
  assert '/crsis47-public-site/uniform/case010.webp' in content,(lang,route)
  for field in ['source_url','license_url']:assert case010['photo_credit'][field] in content,(lang,route,field)
 detail=(root/prefix/'case-studies/010-the-identity-trap/index.html').read_text(encoding='utf8')
 assert 'https://payhip.com/b/58Fuo' in detail and 'LCCN 2017659721' in detail
 for field in ['source_url','license_url']:assert case010['photo_credit'][field] in detail,(lang,field)
for lang in langs:
 prefix='' if lang=='en' else lang+'/'
 for route in ['','case-studies/']:
  content=(root/prefix/(route+'index.html')).read_text(encoding='utf8')
  assert content.count('href="https://payhip.com/b/xJnF0"')==3,(lang,route)
  assert '/crsis47-public-site/uniform/case011.webp' in content,(lang,route)
  for field in ['source_url','license_url']:assert case011['photo_credit'][field] in content,(lang,route,field)
 detail=(root/prefix/'case-studies/011-the-authorization-divide/index.html').read_text(encoding='utf8')
 assert 'https://payhip.com/b/xJnF0' in detail and 'Calvin Beale / USDA' in detail
 for field in ['source_url','license_url']:assert case011['photo_credit'][field] in detail,(lang,field)
print('PASS: uniform hashes, fourteen locale interfaces, locked glossary terms, no old app template and future item routes')

# Search must include the current catalog and public glossary in each selected locale.
from uniform.search_support import glossary_blocks,tag_glossary
glossary_count=len(glossary_blocks(tag_glossary(Path('uniform/glossary_body.html').read_text(encoding='utf8'))))
for lang in langs:
 prefix='' if lang=='en' else lang+'/'
 index=json.loads((root/prefix/'search-index.json').read_text(encoding='utf8'))
 assert index['language']==lang
 documents=index['documents']
 assert len(documents)==len(cat['books'])+len(cat['cases'])+glossary_count
 assert len({d['id'] for d in documents})==len(documents)
 assert sum(d['category']=='books' for d in documents)==len(cat['books'])
 assert sum(d['category']=='cases' for d in documents)==len(cat['cases'])
 assert sum(d['category']=='glossary' for d in documents)==glossary_count
 for d in documents:
  assert d['title'] and d['url'].startswith('/crsis47-public-site/'+prefix)
  rel,_,fragment=d['url'].removeprefix('/crsis47-public-site/').partition('#')
  dest=root/rel
  if dest.is_dir():dest=dest/'index.html'
  assert dest.is_file(),d['url']
  if fragment:assert 'id="'+fragment+'"' in dest.read_text(encoding='utf8'),d['url']
 search_page=(root/prefix/'search/index.html').read_text(encoding='utf8')
 assert 'role="search"' in search_page and 'aria-live="polite"' in search_page
 for category in ['all','books','cases','glossary']:assert 'data-category="'+category+'"' in search_page
 assert 'home-search-query' in (root/prefix/'index.html').read_text(encoding='utf8')
print('PASS: localized search indexes, category totals, unique results, valid routes, glossary anchors and accessible controls')
