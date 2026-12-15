"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-05/'
RELEASE='source-releases/us-title29-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);parts=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in parts for d in load(ROOT/n)['documents']]
assert len(docs)==715 and len(olddocs)==2689 and registry['documents']==olddocs+docs and registry['totalDocuments']==3404 and registry['distinctRetainedBodyHashes']==3402
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='c2c00472acf4374b5ad66b4e5f3de593d24a90732df039289c6ce723bf45024c'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title29.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title29-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
protected=load(ROOT/release['protectedManifestPath'])['files'];assert len(protected)==5425
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256']
oldmanifest=json.loads(base64.b64decode(snapshot['filesBase64']['site-manifest.json']))
pages={n:(ROOT/n).read_text(encoding='utf-8') for n in oldmanifest['pages'] if n not in ['index.html','en/index.html','zh/index.html','es/index.html']}
for j,d in enumerate(docs):
 assert d['codeTitle']==29 and d['repository']=='world-law-us-05' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 29 source release</a>'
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
'ko':'Title 29 영어 원문 조문·판본 715건, 본문 해시 714개, 기존 미국 디렉터리에 없던 정확한 문구 713종. Non-positive-law 편집본입니다. 분리가능성 조항의 동일 문구는 서로 다른 1933·1947·1970년 법률에서 각 맥락을 유지합니다. 원래 번호·출처·문자·계층·재편계획·행정명령을 보존합니다. 표 10개를 생략한 6페이지는 부분 재현입니다. 빈 상태 130개와 주석 내 33개 노드는 본문 수에서 제외합니다. 편 전체 제정일·개별 시행일·현재 효력·전수 수록을 보증하지 않습니다.',
'en':'715 original English Title29 Code snapshots,714 retained body hashes and713 wordings new to the precedingUSdirectory. Non-positive-law compilation. Identical separability wording retains its distinct1933/1947/1970Act and chapter contexts. Preserve original numbers, words, credits, hierarchy, Reorganization Plans and Executive Orders. Six pages are partial because10normative tables are omitted. The130empty status blocks and33note-contained nodes are not body pages. No title-wide enactment, individual commencement, current-force or completeness certification.',
'zh':'第29编英语原文715份、正文哈希714个，先前美国目录没有的确切文字713种。非整编制定法汇编。相同可分割性条款保留1933、1947、1970年各法及章节语境。保留原始编号、文字、引文、层级、重组计划与行政命令。6页因省略10个规范表格而为部分再现。130个无正文状态区块与注释内33个节点不计正文。不保证整编制定日、各条施行日、现行效力或完整收录。',
'es':'715 textos originales en inglés del Título29,714 hashes y713 formulaciones nuevas para el directorio previo. Compilación no promulgada íntegramente como título. La cláusula idéntica de separabilidad conserva los contextos de leyes distintas de1933,1947 y1970. Se preservan números, palabras, citas, jerarquía, planes de reorganización y órdenes ejecutivas. Seis páginas son parciales por10tablas omitidas. No se cuentan130bloques sin texto ni33nodos en notas. Sin certificación de promulgación de todo el título, vigencia individual ni cobertura completa.'}
items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
oldDirectories=release['previousPublication']['immutableReleaseDirectories'];assert len(oldDirectories)==3
packages=[('source-releases/us-title26-pl119-154-20261215/','Title26 · Internal Revenue Code',1900),('source-releases/us-title27-pl119-154-20261215/','Title27 · Intoxicating Liquors',22),('source-releases/us-title28-pl119-154-20261215/','Title28 · Judiciary and Judicial Procedure',767),(RELEASE,'Title29 · Labor',715)]
generalScope='3,404 original English Code snapshots;3,403 original identifiers and3,402 retained body hashes from Titles26–29. Titles26,27and29 are non-positive-law compilations;Title28 is positive law. Sixty-one pages are partial because normative tables are omitted. Same-numbered separate enactments and same-wording different enactment contexts remain distinct. Preserve original Acts, Plans, Executive Orders, credits and dates. Interface language does not translate legal bodies. No completeness or individual current-force certification.'
for lang,(path,label) in languages.items():
 general='<h1>'+escape(label)+'</h1><p class="scope">'+generalScope+'</p><ol>'
 for rel,title,count in packages:general+='<li><div class="document"><a class="document-link" href="'+BASE+rel+path+'">'+escape(title)+'</a><p class="edition">'+str(count)+' original English snapshots · Online@119-154</p><a href="'+BASE+rel+'sitemap.xml">Release sitemap</a></div></li>'
 general+='</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us-04/">Titles20–25</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+RELEASE+'license/">Title29 source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title29 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title29-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Original English bodies. XML created2026-10-23T11:36:47; release current-through label2026-12-02. Neither certifies individual commencement. Ten normative tables and editorial notes are omitted at marked source positions.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol></section>'
 pages[RELEASE+path+'index.html']=page(title,BASE+RELEASE+path,lang,archive)
licenseBody='<article><h1>Title29 source and reuse</h1><p>'+escape(release['sourceReuseScope'])+'</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> · <a href="https://www.govinfo.gov/about/policies">Government publication policies</a>. Government hosting alone does not license private works.</p><p><a href="'+BASE+RELEASE+'">Fixed source directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S. Code Title29',BASE+RELEASE+'license/','en',licenseBody)
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode()
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))==3428;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+p for p,_ in languages.values()];assert len(set(fixed))==719;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections':3403,'distinctSourceIdentifiers':3403,'sourceSnapshotRecords':3404,'sourceTitlePackages':4,'codeTitlePackages':4,'appendixPackages':0,'compiledActSections':0,'federalCourtRules':0,'localNormativeBodyDocuments':3343,'sourceExcerptDocuments':61,'tableExcerptDocuments':61,'figureExcerptDocuments':0,'localLawDocuments':3404,'localHtmlPages':3428,'sitemapUrls':3428,'immutableReleaseSitemapURLs':3420,'noteContainedSectionsNotCounted':249,'emptyStatusOnlySourceBlocksNotCounted':454,'ruleReferencePlaceholdersNotCounted':0,'externalScheduleReferencesNotCounted':0}
publication={**release['previousPublication'],'counts':counts,'asOf':release['asOf'],'immutableReleaseDirectories':oldDirectories+[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':715,'codeSectionSnapshots':715,'compiledActSections':0,'federalCourtRules':0,'sitemapURLs':719}],'sourceScope':generalScope,'newReleaseScope':release['sourceReuseScope'],'humanLegalReview':False,'currentLegalForceCertified':False}
for n in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/n,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-05','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256'],'Protected original changed:'+n
sizes=[f.stat().st_size for f in ROOT.rglob('*') if f.is_file()];assert len(pages)==3428 and sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'builtHTML':3428,'sourceSnapshots':3404,'newSourceSnapshots':715,'newFixedSitemapURLs':719,'protectedFilesUnchanged':5425,'candidateBytesBeforeNewValidator':sum(sizes),'largestFileBytes':max(sizes),'capacityApprovedForPublication':False,'machineTranslatedBodies':0}),flush=True)
