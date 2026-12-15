"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-05/'
RELEASE='source-releases/us-title28-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);parts=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in parts for d in load(ROOT/n)['documents']]
assert len(docs)==767 and len(olddocs)==1922 and registry['documents']==olddocs+docs and registry['totalDocuments']==2689 and registry['distinctRetainedBodyHashes']==2688
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='d84b5d73fd34a868be81f3c81254ee09bd98f60840c50c5f27db949057ea5fa6'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title28.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title28-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
protected=load(ROOT/release['protectedManifestPath'])['files'];assert len(protected)==3876
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256']
oldmanifest=json.loads(base64.b64decode(snapshot['filesBase64']['site-manifest.json']))
pages={n:(ROOT/n).read_text(encoding='utf-8') for n in oldmanifest['pages'] if n not in ['index.html','en/index.html','zh/index.html','es/index.html']}
for j,d in enumerate(docs):
 assert d['codeTitle']==28 and d['repository']=='world-law-us-05' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 28 source release</a>'
 if j:nav+='<a rel="prev" href="'+docs[j-1]['canonicalUrl']+'">Previous section</a>'
 if j+1<len(docs):nav+='<a rel="next" href="'+docs[j+1]['canonicalUrl']+'">Next section</a>'
 nav+='</nav>'
 facts={'Official source':d['sourcePage'],'Source edition':d['sourceReleaseIdentifier'],'Release current-through label':d['releasePointPublicLaw']+' ('+d['releasePointDate']+')','Source publisher':d['sourcePublisher'],'Original legislative citation':d['sourceCredit'],'XML created (metadata, not commencement)':d['sourceXMLCreatedMetadata'],'XML retrieved':d['retrievedAt'],'Official XML SHA-256':d['sourceSha256'],'Retained code body SHA-256':d['retainedStatutoryBodySha256']}
 metadata='<details class="source-facts"><summary>Source and edition</summary><dl>'+''.join('<dt>'+escape(k)+'</dt><dd>'+('<a href="'+escape(v)+'">'+escape(v)+'</a>' if k=='Official source' else escape(v))+'</dd>' for k,v in facts.items())+'</dl></details>'
 context='<p class="scope">'+escape(d['ownSectionEnactmentScope'])+'</p><details class="source-facts"><summary>Statutory context</summary><ul>'+''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])+'</ul></details>'
 if d['officialSourceExcerpt']:context+='<p class="scope"><strong>Partial reproduction.</strong> '+escape(d['sourceExcerptReason'])+' <a href="'+escape(d['sourcePage'])+'">Official source</a> · <a href="'+escape(d['sourceData'])+'">Official source XML</a>.</p>'
 if d['retainedInlineFactualRepealNotices']:context+='<details class="source-facts"><summary>Source annotations</summary><p>Original repeal labels are retained as factual source annotations. Operative clauses, siblings and tails remain preserved; an entire mixed container is not classified as a repeal notice.</p></details>'
 if d.get('retainedInlineFactualActIdentifierReferences'):context+='<details class="source-facts"><summary>Source identifier presentation</summary><p>The bracketed Act identifier retains its original XML dash. This identifier is not a repeal notice. A separately recorded official HTML presentation comparison does not change the original paragraph, source characters or operative text.</p></details>'
 if d.get('retainedInlineFactualAppendixRepealNotices'):context+='<details class="source-facts"><summary>Appendix notice</summary><p>The original bold Appendix A repeal notice and its dash are retained. Its separately bounded citation comparison does not reclassify the surrounding operative civil-liability definition or change source hierarchy, siblings or tails.</p></details>'
 if d.get('officialIndexAddressAlias'):context+='<p class="scope">The official source URL uses an ASCII hyphen; this page preserves the original en dash in the source identifier and section number. This is an address alias only.</p>'
 if d.get('sourceNumberFootnotePresentation'):context+='<p class="scope">The source number includes footnote marker 1. It is a separate note marker, not part of the Code section number. The editorial note is omitted at its original source position.</p>'
 previous=d.get('crossExistingSameWordingDifferentContext')
 if previous:
  label='The same legislative text is classified in more than one code title; this is not a separate enactment.' if previous['contextClassification']=='same-enactment-different-code-classification' else 'The same wording appears in other statutory contexts.'
  context+='<p class="scope">'+label+' '+', '.join('<a href="'+escape(r['canonicalUrl'])+'">'+escape(r['sourceIdentifier'])+'</a>' for r in previous['previousSources'])+'. Original identities, citations and context are retained; no extra unique wording is claimed.</p>'
 if d.get('sameNumberedSeparateEnactment'):context+='<p class="scope">Two different1996 enactments share original section number1932. They are separate statutes, not replacement editions. The original number is preserved. Other section: '+', '.join('<a href="'+BASE+'world-laws/'+escape(peer)+'.html">'+escape(peer)+'</a>' for peer in d['sameNumberedSeparateEnactment']['peerIDs'])+'. Consult each original legislative credit.</p>'
 if d.get('sameWordingDifferentContext'):context+='<p class="scope">The same words occur in separately identified statutory contexts: '+', '.join('<a href="'+BASE+'world-laws/'+escape(peer)+'.html">'+escape(peer)+'</a>' for peer in d['sameWordingDifferentContext']['peerIDs'])+'. Original citations and context are preserved.</p>'
 article='<article lang="en" data-source-identifier="'+escape(d['sourceIdentifier'])+'"><h1>'+escape(d['title'])+'</h1><p class="edition">'+escape(d['versionLabel'])+'</p>'+metadata+context+body+'</article>'
 footer='<footer>Source: <a href="'+escape(d['sourcePage'])+'">Office of the Law Revision Counsel, U.S. House of Representatives</a>. Federal statutory government text: <a href="'+escape(d['rightsUrl'])+'">17 U.S.C. §105</a>. Original English; processed text-only reproduction. Notes and media are omitted at marked positions; factual citations are retained separately. No missing wording is reconstructed. No government endorsement. <a href="'+BASE+RELEASE+'license/">Source and reuse</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 pages[d['localPath']]=page(d['title'],d['canonicalUrl'],'en',nav+article+footer)




languages={'ko':('','미국 법령'),'en':('en/','United States legal texts'),'zh':('zh/','美国法律资料'),'es':('es/','Textos jurídicos de Estados Unidos')}
scopes={
'ko':'Title 28 영어 원문 조문·판본 767건, 원래 조문 식별자 766개. Positive-law 편입니다. 서로 다른 1996년 법률 두 건이 §1932 번호를 공유하므로 각각 보존합니다. 표를 생략한 9페이지는 부분 재현입니다. 본문 없는 상태 39블록·주석 내 101개 노드는 본문 수에서 제외합니다. 1948년 편 제정과 이후 개별 법률·개정을 구별합니다. 개별 시행일·현재 효력·전수 수록을 보증하지 않습니다.',
'en':'767 original English Title28 snapshots,766 original Code identifiers. Positive-law title. Two separate1996 enactments share original section1932; both are preserved. Nine pages omit normative tables and are partial. The39 empty status blocks and101 note-contained nodes are not counted as bodies. The1948 title codification remains distinct from later individual enactments and amendments. No individual commencement, current-force or completeness certification.',
'zh':'第28编英语原文767份，原始条文标识766个。整编制定法。两个独立1996年法律同用第1932条号，分别保留。省略规范表格的9页为部分再现。39个无正文状态区块与注释内101个节点不计正文。1948年整编制定与后续各法、修正分开。不保证各条施行日、现行效力或完整收录。',
'es':'767 textos originales en inglés del Título28 y766 identificadores originales. Título de derecho positivo. Dos leyes distintas de1996 comparten el número1932; ambas se conservan. Nueve páginas son reproducciones parciales por tablas omitidas. No se cuentan39 bloques sin texto ni101 nodos dentro de notas. La codificación de1948 se distingue de promulgaciones y reformas posteriores. Sin certificación de vigencia, inicio individual ni cobertura completa.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
oldDirectories=release['previousPublication']['immutableReleaseDirectories'];assert len(oldDirectories)==2
packages=[('source-releases/us-title26-pl119-154-20261215/','Title26 · Internal Revenue Code',1900),('source-releases/us-title27-pl119-154-20261215/','Title27 · Intoxicating Liquors',22),(RELEASE,'Title28 · Judiciary and Judicial Procedure',767)]
generalScope='2,689 original English code snapshots;2,688 original identifiers and2,688 retained body hashes from Titles26–28. Titles26 and27 are non-positive-law compilations;Title28 is a positive-law title. Fifty-five pages are partial because normative tables are omitted. Two original1932 sections are distinct enactments. Original credits, enactments, commencement, creation and release labels remain distinct. Interface language does not translate original bodies. No completeness or current-force certification.'
for lang,(path,label) in languages.items():
 general='<h1>'+escape(label)+'</h1><p class="scope">'+generalScope+'</p><ol>'
 for rel,title,count in packages:general+='<li><div class="document"><a class="document-link" href="'+BASE+rel+path+'">'+escape(title)+'</a><p class="edition">'+str(count)+' original English snapshots · Online@119-154</p><a href="'+BASE+rel+'sitemap.xml">Release sitemap</a></div></li>'
 general+='</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us-04/">Titles20–25</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+RELEASE+'license/">Title28 source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title28 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title28-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Original English bodies. XML created2026-12-07T09:58:04; release current-through label2026-12-02. Neither is an independently certified individual commencement date. Nine normative tables and editorial notes are omitted at marked source positions.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol></section>'
 pages[RELEASE+path+'index.html']=page(title,BASE+RELEASE+path,lang,archive)
licenseBody='<article><h1>Title28 source and reuse</h1><p>'+escape(release['sourceReuseScope'])+'</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> · <a href="https://www.govinfo.gov/about/policies">Government publication policies</a>. Government hosting alone does not license private works.</p><p><a href="'+BASE+RELEASE+'">Fixed source directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S. Code Title28',BASE+RELEASE+'license/','en',licenseBody)
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode()
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))==2708;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+p for p,_ in languages.values()];assert len(set(fixed))==771;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections':2688,'distinctSourceIdentifiers':2688,'sourceSnapshotRecords':2689,'sourceTitlePackages':3,'codeTitlePackages':3,'appendixPackages':0,'compiledActSections':0,'federalCourtRules':0,'localNormativeBodyDocuments':2634,'sourceExcerptDocuments':55,'tableExcerptDocuments':55,'figureExcerptDocuments':0,'localLawDocuments':2689,'localHtmlPages':2708,'sitemapUrls':2708,'immutableReleaseSitemapURLs':2701,'noteContainedSectionsNotCounted':216,'emptyStatusOnlySourceBlocksNotCounted':324,'ruleReferencePlaceholdersNotCounted':0,'externalScheduleReferencesNotCounted':0}
publication={**release['previousPublication'],'counts':counts,'asOf':release['asOf'],'immutableReleaseDirectories':oldDirectories+[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':767,'codeSectionSnapshots':767,'compiledActSections':0,'federalCourtRules':0,'sitemapURLs':771}],'sourceScope':generalScope,'newReleaseScope':release['sourceReuseScope'],'humanLegalReview':False,'currentLegalForceCertified':False}
for n in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/n,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-05','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256'],'Protected original changed:'+n
sizes=[f.stat().st_size for f in ROOT.rglob('*') if f.is_file()];assert len(pages)==2708 and sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'builtHTML':2708,'sourceSnapshots':2689,'newSourceSnapshots':767,'newFixedSitemapURLs':771,'protectedFilesUnchanged':3876,'candidateBytesBeforeNewValidator':sum(sizes),'largestFileBytes':max(sizes),'capacityApprovedForPublication':False,'machineTranslatedBodies':0}),flush=True)
