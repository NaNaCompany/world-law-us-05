"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-05/'
RELEASE='source-releases/us-title26-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
assert len(docs)==1900 and registry['documents']==docs and registry['distinctRetainedBodyHashes']==1899
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='4392625468adc0e7c6aa11957e1bf3a4253a87af3b60730d49d215a832ddcc18'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title26.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title26-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):
 return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
pages={}
for j,d in enumerate(docs):
 assert d['codeTitle']==26 and d['repository']=='world-law-us-05' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 26 source release</a>'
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
 if d.get('sameWordingDifferentContext'):context+='<p class="scope">The same words occur in separately identified statutory contexts: '+', '.join('<a href="'+BASE+'world-laws/'+escape(peer)+'.html">'+escape(peer)+'</a>' for peer in d['sameWordingDifferentContext']['peerIDs'])+'. Original citations and context are preserved.</p>'
 article='<article lang="en" data-source-identifier="'+escape(d['sourceIdentifier'])+'"><h1>'+escape(d['title'])+'</h1><p class="edition">'+escape(d['versionLabel'])+'</p>'+metadata+context+body+'</article>'
 footer='<footer>Source: <a href="'+escape(d['sourcePage'])+'">Office of the Law Revision Counsel, U.S. House of Representatives</a>. Federal statutory government text: <a href="'+escape(d['rightsUrl'])+'">17 U.S.C. §105</a>. Original English; processed text-only reproduction. Notes and media are omitted at marked positions; factual citations are retained separately. No missing wording is reconstructed. No government endorsement. <a href="'+BASE+RELEASE+'license/">Source and reuse</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 pages[d['localPath']]=page(d['title'],d['canonicalUrl'],'en',nav+article+footer)




languages={'ko':('','미국 법령'),'en':('en/','United States legal texts'),'zh':('zh/','美国法律资料'),'es':('es/','Textos jurídicos de Estados Unidos')}
scopes={
'ko':'Title 26 영어 원문 조문·판본 1,900건. 원문과 입법 출처를 보존합니다. 표 75개를 생략한 46페이지는 부분 재현입니다. 본문 없는 상태 262블록과 주석 내 조문 115개는 본문 수에서 제외합니다. 편집본의 non-positive-law 표시는 기초 내국세법의 제정 사실을 부정하지 않습니다. 모든 현행 조문에 1954년 제정일을 부여하지 않습니다. 주석·그림·표·수식은 표시된 위치에서 생략합니다. 개별 시행일·현재 효력·전수 수록을 보증하지 않습니다.',
'en':'1,900 original English Title 26 section snapshots. Seventy-five tables omitted in 46 partial reproductions. The 262 empty status blocks and 115 note-contained sections are not admitted body pages. Non-positive-law compilation metadata does not deny enactment of the underlying Internal Revenue Code legislation or assign every current provision to 1954. Original identifiers, words, citations and context remain. Notes and media are omitted at marked positions. No completeness or current-force certification.',
'zh':'第26编英语原文1,900份。75张表格省略，46页标为部分再现。262个无正文状态区块及注释内115条不计入正文。非实定法汇编标记不否认基础国内税收法的制定，也不将所有现行条文归为1954年制定。保留原始编号、用语、引文和上下文。注释和媒体在标示位置省略。不保证完整收录或当前效力。',
'es':'1.900 textos originales en inglés del Título 26. Se omiten 75 tablas en 46 reproducciones parciales. Los 262 bloques sin texto y 115 secciones en notas no son páginas de texto admitidas. La clasificación de compilación no positiva no niega la promulgación de la legislación tributaria subyacente ni atribuye todas las disposiciones actuales a 1954. Se conservan identidades, palabras, citas y contexto. Notas y medios se omiten en posiciones marcadas. Sin garantía de cobertura completa ni vigencia actual.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English'+(' · Partial reproduction' if d['officialSourceExcerpt'] else '')+'</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
other='<p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us/">U.S. shard 1</a> · <a href="https://nanalab.kr/world-law-us-02/">U.S. shard 2</a> · <a href="https://nanalab.kr/world-law-us-03/">U.S. shard 3</a> · <a href="https://nanalab.kr/world-law-us-04/">Titles 20–25</a></p>'
for lang,(path,label) in languages.items():
 general='<h1>'+escape(label)+'</h1><p class="scope">'+scopes[lang]+'</p><p>Interface language does not translate original English legal bodies.</p><p><a href="'+BASE+RELEASE+path+'">Title 26 · Internal Revenue Code · Online@119-154</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a></p><ol>'+items+'</ol>'+other
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title 26 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title26-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Original English bodies. XML created 2026-11-13T01:13:31; release current-through label 2026-12-02. Neither is an independently certified commencement date. Original legislative credits and statutory context remain.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol>'+other+'</section>'
 pages[RELEASE+path+'index.html']=page(title,BASE+RELEASE+path,lang,archive)
licenseBody='<article><h1>Title 26 source and reuse</h1><p>'+escape(release['sourceReuseScope'])+'</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> · <a href="https://www.govinfo.gov/about/policies">Government publication policies</a> · <a href="https://uscode.house.gov/about_code.html">About the Code</a>. Government hosting alone does not license private or transferred-copyright works.</p><p><a href="'+BASE+RELEASE+'">Fixed source directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S. Code Title 26',BASE+RELEASE+'license/','en',licenseBody)
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode()
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))==1909;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+p for p,_ in languages.values()];assert len(set(fixed))==1904;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections':1900,'distinctSourceIdentifiers':1900,'sourceSnapshotRecords':1900,'sourceTitlePackages':1,'codeTitlePackages':1,'appendixPackages':0,'compiledActSections':0,'federalCourtRules':0,'localNormativeBodyDocuments':1854,'sourceExcerptDocuments':46,'tableExcerptDocuments':46,'figureExcerptDocuments':0,'localLawDocuments':1900,'localHtmlPages':1909,'sitemapUrls':1909,'immutableReleaseSitemapURLs':1904,'noteContainedSectionsNotCounted':115,'emptyStatusOnlySourceBlocksNotCounted':262,'ruleReferencePlaceholdersNotCounted':0,'externalScheduleReferencesNotCounted':0}
publication={'repository':'world-law-us-05','counts':counts,'asOf':release['asOf'],'sourceFamily':registry['sourceFamily'],'sourceFamilies':registry['sourceFamilies'],'immutableReleaseDirectories':[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':1900,'codeSectionSnapshots':1900,'compiledActSections':0,'federalCourtRules':0,'sitemapURLs':1904}],'sourceScope':release['sourceReuseScope'],'humanLegalReview':False,'currentLegalForceCertified':False}
for n in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/n,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-05','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
sizes=[f.stat().st_size for f in ROOT.rglob('*') if f.is_file()]
assert len(pages)==1909 and sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'builtHTML':1909,'sourceSnapshots':1900,'newFixedSitemapURLs':1904,'candidateBytesBeforeValidator':sum(sizes),'largestFileBytes':max(sizes),'projectGuardBytes':700000000,'capacityApprovedForPublication':False,'machineTranslatedBodies':0}),flush=True)
