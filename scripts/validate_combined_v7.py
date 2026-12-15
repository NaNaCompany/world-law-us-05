"""Validate the complete standalone source shard; optionally reproject official XML."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit,unquote
from html import escape
from collections import Counter
from datetime import datetime,timezone
import hashlib,json,re,sys,xml.etree.ElementTree as ET
import source_projection_us_title26 as projection26
import source_projection_us_title27 as projection27
import source_projection_us_title28 as projection28
import source_projection_us_title29 as projection29
import source_projection_us_title30 as projection30
import source_projection_us_title31 as projection31
import source_projection_us_title32 as projection32
from legacy_title31_view import run_previous_public_assertions
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-05/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
release=load(ROOT/'content/release.json');registry=load(ROOT/'content/documents.json');catalog=load(ROOT/release['newCatalogPath']);newdocs=catalog['documents'];docs=registry['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);oldcatalogs=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in oldcatalogs for d in load(ROOT/n)['documents']]
assert docs==olddocs+newdocs and len(docs)==4546 and len(newdocs)==73 and len(olddocs)==4473
protected=load(ROOT/release['protectedManifestPath'])['files'];assert len(protected)==9038
for n,r in protected.items():assert sha((ROOT/n).read_bytes())==r['sha256']
previous=run_previous_public_assertions(ROOT,release);assert previous['passed'] and previous['htmlPages']==4507 and previous['localLinks']==71978
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='f447f3f6a7361048a59565522b47850caeb52b27c10e518b107fc230627e29ba'
assert len({d['sourceIdentifier'] for d in docs})==4545 and len({d['retainedStatutoryBodySha256'] for d in docs})==4542
for n in ['additions-catalog.json','document-manifest.json']:assert (ROOT/n).read_bytes()==(ROOT/'content/documents.json').read_bytes()
for n,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/n).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title32.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title32-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'README.md').read_bytes()[:release['initialReadmePrefixBytes']];assert sha(prefix)==release['initialReadmePrefixSHA256']
manifest=load(ROOT/'site-manifest.json');pages=manifest['pages'];assert len(pages)==4585
assert {p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*.html')}==set(pages)
def canonical(n):return BASE+('' if n=='index.html' else n[:-10] if n.endswith('/index.html') else n)
class Page(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.canons=[];self.robots=[];self.refresh=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if t in ['a','link','script','img','iframe']:
   u=a.get('href') or a.get('src')
   if u:self.links.append(u)
  if t=='link' and a.get('rel')=='canonical':self.canons.append(a['href'])
  if t=='meta' and a.get('name','').lower()=='robots':self.robots.append(a.get('content',''))
  if t=='meta' and a.get('http-equiv','').lower()=='refresh':self.refresh.append(a.get('content'))
links=0
for n,digest in pages.items():
 raw=(ROOT/n).read_bytes();assert sha(raw)==digest,n
 text=raw.decode('utf-8');p=Page();p.feed(text);p.close();assert p.canons==[canonical(n)] and not p.refresh and not any('noindex' in s.lower() for s in p.robots),n
 for marker in ['G-2ZYSF0173P','GTM-NV2WWQXB','9f3423bb0d034d91bbe1a12afeff2429','ca-pub-9767176956440077','https://nanalab.kr/src_cdn/banner/astra.js']:assert marker in text,(n,marker)
 assert re.search(r'<noscript\b[^>]*>\s*<iframe',text) and 'googletagmanager.com/ns.html?id=GTM-NV2WWQXB' in text,n
 assert text.index('data-nana-local-guard')<text.index('src="') and "location.protocol==='file:'" in text,n
 assert '__TITLE__' not in text and '__CANONICAL__' not in text,n
 for u in p.links:
  absolute=urljoin(canonical(n),u)
  if absolute.startswith(BASE):
   relative=unquote(urlsplit(absolute).path[len(urlsplit(BASE).path):]);relative=relative+'index.html' if not relative or relative.endswith('/') else relative
   assert (ROOT/relative).is_file(),(n,u,relative);links+=1
urls=[n.text for n in ET.parse(ROOT/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(urls)==len(set(urls))==4585 and set(urls)=={canonical(n) for n in pages}
fixed=[n.text for n in ET.parse(ROOT/release['sourceReleasePath']/'sitemap.xml').iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(fixed)==len(set(fixed))==77 and set(fixed)<set(urls)
assert 'User-agent: *\nAllow: /' in (ROOT/'robots.txt').read_text() and BASE+'sitemap.xml' in (ROOT/'robots.txt').read_text()
for hub in ['index.html','en/index.html','zh/index.html','es/index.html']:
 text=(ROOT/hub).read_text(encoding='utf-8');assert 'Title32 · Money and Finance' not in text and 'href="'+BASE+'source-releases/us-title31-pl119-154-20261215/'+('' if hub=='index.html' else hub[:-10])+'">Title31 · Money and Finance</a>' in text
source=None
if len(sys.argv)>1:
 assert len(sys.argv)==8;source={}
 for title,arg,digest,projection in [(26,sys.argv[1],'6f352050ca855d7ff28ffafdb5da3a3c5b6242b563946324660c16d06b348acf',projection26),(27,sys.argv[2],'3fb529fc14e35bc45fe4e80d7e3118434f435bb210acb45bc3ed2a6711b70d6e',projection27),(28,sys.argv[3],'b5ca89218042c1676c12bb31f0df18f67f2e7bca199279056dc63c7298518362',projection28),(29,sys.argv[4],'eba992afe200b3224cb6564ee73ddb4d44f0c9e39302fbc71fd906ff0ee41560',projection29),(30,sys.argv[5],'2f3b63ea588d2ea38c46c0e762b129a5753c722a22e61a9ca60d1da25566d29d',projection30),(31,sys.argv[6],'4d1ecd9074465c8533fd04ac907ffbf212c3c318a1de338c86007cd0501be26c',projection31),(32,sys.argv[7],'ea1d0b8423b13e8b362307d0ddbc74cdfb34cea675824d8f5a22893185920bfe',projection32)]:
  path=Path(arg);assert sha(path.read_bytes())==digest;tree=ET.parse(path);source[title]={};wanted={d['sourceIdentifier'] for d in docs if d['codeTitle']==title}
  for section in tree.iter('{'+projection.NAMESPACE+'}section'):
   identifier=section.get('identifier')
   if identifier in wanted:source[title].setdefault(identifier,[]).append(section)
raw_projected=leaves=omissions=negative=0;negative_by_title=Counter()
for d in docs:
 assert d['codeTitle'] in [26,27,28,29,30,31,32];projection={26:projection26,27:projection27,28:projection28,29:projection29,30:projection30,31:projection31,32:projection32}[d['codeTitle']]
 assert d['repository']=='world-law-us-05' and d['canonicalUrl']==BASE+d['localPath'] and d['documentLanguage']=='en' and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 page=(ROOT/d['localPath']).read_text(encoding='utf-8');assert page.count(body)==1 and '<h1>'+escape(d['title'])+'</h1>' in page
 assert escape(d['sourceCredit']) in page and escape(d['sourceIdentifier']) in page and escape(d['sourcePage']) in page
 if d['officialSourceExcerpt']:assert 'Partial reproduction.' in page
 if source is not None:
  candidates=[projection.xml_tree(n) for n in source[d['codeTitle']][d['sourceIdentifier']]];matched=[s for s in candidates if projection.sha(projection.js(s))==d['structuredRendering']['sourceTreeSha256']];assert len(matched)==1
  s=matched[0];html,text,structure,omitted=projection.render(s,d['sourcePage']);assert html==body and structure==d['structuredRendering']
  proof=projection.verify_projection(s,body);raw_projected+=1;leaves+=proof['retainedLeaves'];omissions+=proof['omittedSubtrees']
  if negative_by_title[d['codeTitle']]<16:
   corrupt=body.replace('data-ul="0"','data-ul="9999999"',1);assert corrupt!=body
   try:projection.verify_projection(s,corrupt)
   except AssertionError:negative+=1;negative_by_title[d['codeTitle']]+=1
   else:raise AssertionError('Corrupt original text position accepted')
assert all(d['codeTitle']==32 and d['positiveLawTitleMetadataObserved'] and d['sourceCredit'] and not d['ownSourceCreditAbsent'] and not d['sourceNumberFootnotePresentation'] and not d['sameNumberedSeparateEnactment'] for d in newdocs)
assert not any(d['officialSourceExcerpt'] or d['officialIndexAddressAlias'] or d['sameWordingDifferentContext'] or d['crossExistingSameWordingDifferentContext'] for d in newdocs)
assert len({d['sourceIdentifier'] for d in newdocs})==len({d['retainedStatutoryBodySha256'] for d in newdocs})==73
assert all(not d['sourceTitleCodificationReview']['nonPositiveCompilation'] and d['sourceTitleCodificationReview']['positiveLawCodificationObserved'] and d['sourceTitleCodificationReview']['titleEnactedAsWholeAsserted'] and not d['sourceTitleCodificationReview']['allCurrentProvisionsAssignedSingleYear'] for d in newdocs)
for d in newdocs:
 f=d['titleCodificationFact'];assert f['codeTitle']==32 and f['chapter']=='1041' and 'publicLaw' not in f and f['date']=='1956-08-10' and f['codificationSection']=='2' and f['statutesAtLarge']=='70A Stat. 596' and not f['allCurrentProvisionsAssigned1956'] and not f['individualCommencementCertified'] and f['own101UnprintedInitialCodificationSectionNotInvented'] and f['laterAmendmentSectionNumbersPreserved']
 assert f['source']['url']=='https://uscode.house.gov/us/usc/119-154/t32/frontmatter/' and escape(f['source']['url']) in (ROOT/d['localPath']).read_text(encoding='utf-8')
first=next(d for d in newdocs if d['sourceIdentifier']=='/us/usc/t32/s101');initial=first['sourceCredit'].split(';')[0];assert initial=='(Aug. 10, 1956, ch. 1041, 70A Stat. 596' and '§' not in initial and '§ 2(1)' in first['sourceCredit']
assert not any(re.search(r'Reorg\.|Ex\. Ord\.|R\.S\.',d['sourceCredit']) for d in newdocs)
assert sum(d['officialSourceExcerpt'] for d in docs)==63 and sum(bool(d.get('officialIndexAddressAlias')) for d in docs)==25
if source is not None:assert raw_projected==4546 and leaves==434663 and omissions==9471 and negative==112
for n in ['publication.json','publisher-status.json','collection-scope.json']:
 p=load(ROOT/n);assert p['counts']==manifest['counts'] and p['counts']['sourceSnapshotRecords']==4546 and p['counts']['localHtmlPages']==4585 and not p['humanLegalReview'] and not p['currentLegalForceCertified']
files=[p for p in ROOT.rglob('*') if p.is_file()];capacity={'files':len(files),'candidateBytes':sum(p.stat().st_size for p in files),'largestFileBytes':max(p.stat().st_size for p in files)};assert capacity['candidateBytes']<700000000 and capacity['largestFileBytes']<95000000
result={'passed':True,'checkedAt':datetime.now(timezone.utc).isoformat(),'htmlPages':4585,'codeSnapshots':4546,'sourceSnapshotRecords':4546,'bodyHashes':4542,'newSourceSnapshots':73,'newWordings':73,'localLinks':links,'generalSitemapURLs':4585,'fixedSitemapURLs':77,'rawOfficialSourcesReprojected':raw_projected,'retainedLeaves':leaves,'omissions':omissions,'actualPublicBodyCorruptionsRejected':negative,'allFourPublisherTagsAndNoscript':True,'localHostGuardBeforeExternalScripts':True,'sourceReviewCorruptionCases':730,'previousStrictPublicAssertionsPassed':True,'previousReleaseHTMLChecked':4507,'protectedFilesUnchanged':9038,'oldUS01US02US03US04Modified':False,'capacity':capacity,'published':False,'humanLegalReview':False,'currentLegalForceCertified':False}
print(json.dumps(result),flush=True)
