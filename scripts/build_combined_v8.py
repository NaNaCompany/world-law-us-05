"""Build original code bodies and immutable release discovery with shared publisher templates."""
from pathlib import Path
from html import escape
import hashlib,json,os,base64
ROOT=Path(__file__).resolve().parents[1]
BASE='https://nanalab.kr/world-law-us-05/'
RELEASE='source-releases/us-title33-pl119-154-20261215/'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(v):return hashlib.sha256(v if isinstance(v,bytes) else v.encode()).hexdigest()
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists() and p.read_bytes()==raw:return
 temp=p.with_name(p.name+'.build-tmp');assert not temp.exists();temp.write_bytes(raw);os.replace(temp,p)
def save(p,d):put(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
registry=load(ROOT/'content/documents.json');release=load(ROOT/'content/release.json');docs=load(ROOT/release['newCatalogPath'])['documents']
snapshot=load(ROOT/release['previousMutableSnapshotPath']);parts=snapshot['aliases']['content/documents.json']['catalogs'];olddocs=[d for n in parts for d in load(ROOT/n)['documents']]
assert len(docs)==1322 and len(olddocs)==4546 and registry['documents']==olddocs+docs and registry['totalDocuments']==5868 and registry['distinctRetainedBodyHashes']==5863
assert sha((ROOT/release['newCatalogPath']).read_bytes())==release['newCatalogSha256']=='4f18fff8b6b227a38d12c817b798b3ed01576c8f54f4cf80fda4b17e9ab36b50'
for name,digest in release['sourceTemplateHashes'].items():assert sha((ROOT/name).read_bytes())==digest
assert sha((ROOT/'scripts/source_projection_us_title33.py').read_bytes())==release['newRendererSha256']
assert sha((ROOT/'scripts/source_projection_us_title33-pins.json').read_bytes())==release['newPinsSha256']
prefix=(ROOT/'templates/page-prefix.tpl').read_text(encoding='utf-8');suffix=(ROOT/'templates/page-suffix.tpl').read_text(encoding='utf-8')
def page(title,url,lang,body):return prefix.replace('__TITLE__',escape(title)).replace('__CANONICAL__',escape(url)).replace('__LANG__',lang)+'<main>'+body+'</main>'+suffix
protected=load(ROOT/release['protectedManifestPath'])['files'];assert len(protected)==9199
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256']
oldmanifest=json.loads(base64.b64decode(snapshot['filesBase64']['site-manifest.json']))
pages={n:(ROOT/n).read_text(encoding='utf-8') for n in oldmanifest['pages'] if n not in ['index.html','en/index.html','zh/index.html','es/index.html']}
for j,d in enumerate(docs):
 assert d['codeTitle']==33 and d['repository']=='world-law-us-05' and d['canonicalUrl']==BASE+d['localPath'] and d['machineTranslation'] is False
 body=load(ROOT/'content/bodies'/(d['id']+'.json'))['html'];assert sha(body)==d['structuredRendering']['htmlSha256']
 nav='<nav><a href="'+BASE+RELEASE+'">Title 33 source release</a>'
 if j:nav+='<a rel="prev" href="'+docs[j-1]['canonicalUrl']+'">Previous section</a>'
 if j+1<len(docs):nav+='<a rel="next" href="'+docs[j+1]['canonicalUrl']+'">Next section</a>'
 nav+='</nav>'
 facts={'Official source':d['sourcePage'],'Source edition':d['sourceReleaseIdentifier'],'Release current-through label':d['releasePointPublicLaw']+' ('+d['releasePointDate']+')','Source publisher':d['sourcePublisher'],'Original legislative citation':d['sourceCredit'],'XML created (metadata, not commencement)':d['sourceXMLCreatedMetadata'],'XML retrieved':d['retrievedAt'],'Official XML SHA-256':d['sourceSha256'],'Retained code body SHA-256':d['retainedStatutoryBodySha256']}
 metadata='<details class="source-facts"><summary>Source and edition</summary><dl>'+''.join('<dt>'+escape(k)+'</dt><dd>'+('<a href="'+escape(v)+'">'+escape(v)+'</a>' if k=='Official source' else escape(v))+'</dd>' for k,v in facts.items())+'</dl></details>'
 context='<p class="scope">'+escape(d['ownSectionEnactmentScope'])+'</p><details class="source-facts"><summary>Statutory context</summary><ul>'+''.join('<li>'+escape(str(c['heading'] or c['sourceIdentifier']))+'</li>' for c in d['sourceContext'])+'</ul></details>'
 if d['officialSourceExcerpt']:context+='<p class="scope"><strong>Partial reproduction.</strong> '+escape(d['sourceExcerptReason'])+' <a href="'+escape(d['sourcePage'])+'">Official source</a> · <a href="'+escape(d['sourceData'])+'">Official source XML</a>.</p>'
 pre=d.get('sourcePreexistingOmission')
 if pre:
  assert pre['sourceOriginalOmittedMarkers']==5 and pre['XMLLabelsRetainedExactly'] and not pre['missingOriginalWordingReconstructed']
  context+='<details class="source-facts"><summary>Omission in the original Code</summary><p>The official Code source leaves out five boundary descriptions in subsection (a)(1)–(5). This page preserves the numbers and headings supplied by the original XML. It does not reconstruct the missing descriptions. <a href="'+escape(pre['originalStatutesURL'])+'">Original descriptions: '+escape(pre['originalStatutesPages'])+'</a>. Consult the source and subsequent amendments for legal applicability.</p></details>'
 if d['retainedInlineFactualRepealNotices']:context+='<details class="source-facts"><summary>Source annotations</summary><p>Original repeal labels are retained as factual source annotations. Operative clauses, siblings and tails remain preserved; an entire mixed container is not classified as a repeal notice.</p></details>'
 if d.get('retainedInlineFactualActIdentifierReferences'):context+='<details class="source-facts"><summary>Source identifier presentation</summary><p>The bracketed Act identifier retains its original XML dash. This identifier is not a repeal notice. A separately recorded official HTML presentation comparison does not change the original paragraph, source characters or operative text.</p></details>'
 if d.get('retainedInlineFactualAppendixRepealNotices'):context+='<details class="source-facts"><summary>Appendix notice</summary><p>The original bold Appendix A repeal notice and its dash are retained. Its separately bounded citation comparison does not reclassify the surrounding operative civil-liability definition or change source hierarchy, siblings or tails.</p></details>'
 if d.get('officialIndexAddressAlias'):context+='<p class="scope">The official source URL uses an ASCII hyphen; this page preserves the original en dash in the source identifier and section number. This is an address alias only.</p>'
 if d.get('sourceNumberFootnotePresentation'):context+='<p class="scope">The source number includes footnote marker 1. It is a separate note marker, not part of the Code section number. The editorial note is omitted at its original source position.</p>'
 previous=d.get('crossExistingSameWordingDifferentContext')
 if previous:
  label='The same legislative text is classified in more than one code title; this is not a separate enactment.' if previous['contextClassification']=='same-enactment-different-code-classification' else 'The same wording appears in other statutory contexts.'
  context+='<p class="scope">'+escape(previous['classification'])+' '+label+' '+', '.join('<a href="'+escape(r['canonicalUrl'])+'">'+escape(r['sourceIdentifier'])+'</a>' for r in previous['previousSources'])+'. Original identities, citations and context are retained; no extra unique wording is claimed.</p>'
 if d.get('sameNumberedSeparateEnactment'):context+='<p class="scope">Two different1996 enactments share original section number1932. They are separate statutes, not replacement editions. The original number is preserved. Other section: '+', '.join('<a href="'+BASE+'world-laws/'+escape(peer)+'.html">'+escape(peer)+'</a>' for peer in d['sameNumberedSeparateEnactment']['peerIDs'])+'. Consult each original legislative credit.</p>'
 if d.get('sameWordingDifferentContext'):context+='<p class="scope">The same words occur in separately identified statutory contexts: '+', '.join('<a href="'+BASE+'world-laws/'+escape(peer)+'.html">'+escape(peer)+'</a>' for peer in d['sameWordingDifferentContext']['peerIDs'])+'. Original citations and context are preserved.</p>'
 if d.get('sameWordingDifferentContext'):context+='<p class="scope">'+escape(d['sameWordingDifferentContext']['classification'])+'</p>'
 article='<article lang="en" data-source-identifier="'+escape(d['sourceIdentifier'])+'"><h1>'+escape(d['title'])+'</h1><p class="edition">'+escape(d['versionLabel'])+'</p>'+metadata+context+body+'</article>'
 footer='<footer>Source: <a href="'+escape(d['sourcePage'])+'">Office of the Law Revision Counsel, U.S. House of Representatives</a>. Federal statutory government text: <a href="'+escape(d['rightsUrl'])+'">17 U.S.C. §105</a>. Original English; processed text-only reproduction. Notes and media are omitted at marked positions; factual citations are retained separately. No missing wording is reconstructed. No government endorsement. <a href="'+BASE+RELEASE+'license/">Source and reuse</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a>.</footer>'
 pages[d['localPath']]=page(d['title'],d['canonicalUrl'],'en',nav+article+footer)




languages={'ko':('','미국 법령'),'en':('en/','United States legal texts'),'zh':('zh/','美国法律资料'),'es':('es/','Textos jurídicos de Estados Unidos')}
scopes={'ko': 'Title 33 영어 원문 조문·판본 1,322건, 본문 해시 1,321개, 기존 미국 디렉터리에 없던 문구 1,319종. 편 전체가 제정된 법률이라고 주장하지 않습니다. 같은 1947년 법률의 두 Code 분류와 다른 법률의 같은 문구 2건은 출처·맥락을 구별합니다. 부분 재현 2건: 표 2개를 생략한 1페이지, 공식 Code 자체에 경계 설명 5개가 없는 1페이지입니다. 빈 상태 247개와 주석 내 77개 노드는 본문에 포함하지 않습니다. 현재 효력·전수 수록·실제 현재 예산을 보증하지 않습니다.', 'en': '1,322 original English Title 33 Code snapshots, 1,321 body hashes and 1,319 wordings new to the preceding US directory. This is a non-positive-law compilation. Two Code classifications of the same 1947 enactment and two wording overlaps with different older Acts retain their own sources and contexts. Two pages are partial: one omits two tables; another already lacks five boundary descriptions in the original Code. Empty statuses (247) and note-contained nodes (77) are not counted as bodies. No completeness, current-force or actual present funding certification.', 'zh': '第33编英语原文1,322份、正文哈希1,321个，先前美国目录没有的文字1,319种。这是非整编制定法汇编。同一1947年法律的两处Code分类及与其他既有法律相同的两种文字均保留各自出处和语境。部分再现2页：1页省略2表；另1页原始Code已省略5处边界描述。247个无正文状态和注释内77节点不计正文。不保证完整收录、现行效力或当前实际拨款。', 'es': '1.322 textos originales en inglés del Título 33, 1.321 hashes y 1.319 formulaciones nuevas para el directorio previo. Compilación no promulgada como título completo. Se conservan dos clasificaciones de una misma ley de 1947 y dos coincidencias con leyes anteriores distintas. Dos páginas son parciales: una omite dos tablas; otra ya carece de cinco descripciones de límites en el Code original. No se cuentan 247 estados sin texto ni 77 nodos en notas. Sin garantía de vigencia, cobertura completa o financiación efectiva actual.'}

items=''.join('<li><div class="document"><a class="document-link" lang="en" href="'+d['canonicalUrl']+'">'+escape(d['title'])+'</a><p class="edition">Online@119-154 · Original English</p><a href="'+d['sourcePage']+'">Official source</a></div></li>' for d in docs)
oldDirectories=release['previousPublication']['immutableReleaseDirectories'];assert len(oldDirectories)==7
packages=[('source-releases/us-title26-pl119-154-20261215/','Title26 · Internal Revenue Code',1900),('source-releases/us-title27-pl119-154-20261215/','Title27 · Intoxicating Liquors',22),('source-releases/us-title28-pl119-154-20261215/','Title28 · Judiciary and Judicial Procedure',767),('source-releases/us-title29-pl119-154-20261215/','Title29 · Labor',715),('source-releases/us-title30-pl119-154-20261215/','Title30 · Mineral Lands and Mining',580),('source-releases/us-title31-pl119-154-20261215/','Title31 · Money and Finance',489),('source-releases/us-title32-pl119-154-20261215/','Title32 · National Guard',73),(RELEASE,'Title33 · Navigation and Navigable Waters',1322)]

generalScope='5,868 original English Code snapshots, 5,867 original identifiers and 5,863 body hashes from Titles 26–33. Titles 28, 31 and 32 are positive law; Titles 26, 27, 29, 30 and 33 are non-positive-law compilations. Of 65 partial pages, 64 omit normative tables and one already lacks boundary descriptions in its original Code source. Separate enactments, different Code classifications and identical wording in distinct statutory contexts remain identified. Preserve original Acts, Plans, Executive Orders, Revised Statutes citations, dates and history. Interface language does not translate legal bodies. No completeness, individual current-force or actual present funding certification.'
for lang,(path,label) in languages.items():
 general='<h1>'+escape(label)+'</h1><p class="scope">'+generalScope+'</p><ol>'
 for rel,title,count in packages:general+='<li><div class="document"><a class="document-link" href="'+BASE+rel+path+'">'+escape(title)+'</a><p class="edition">'+str(count)+' original English snapshots · Online@119-154</p><a href="'+BASE+rel+'sitemap.xml">Release sitemap</a></div></li>'
 general+='</ol><p><a href="https://nanalab.kr/world-law-portal/">World law portal</a> · <a href="https://nanalab.kr/world-law-us-04/">Titles20–25</a> · <a href="'+BASE+'sitemap.xml">Sitemap</a> · <a href="'+BASE+RELEASE+'license/">Title33 source and reuse</a></p>'
 pages[path+'index.html']=page(label,BASE+path,lang,general)
 title=label+' · Title33 · Online@119-154 · 2026-12-15'
 archive='<section data-immutable-source-release="us-title33-pl119-154-20261215"><h1>'+escape(title)+'</h1><p class="scope">'+scopes[lang]+'</p><p class="edition">Fixed source-release directory. Original English bodies. XML created2026-04-17T11:16:26; release current-through label2026-12-02. Neither certifies individual commencement. Two normative tables are omitted in one partial page. Another original Code source already omits five boundary descriptions; its XML labels are preserved and its source omission is marked separately. Other source notes are omitted at marked positions.</p><p><a href="'+BASE+path+'">Current source directory</a> · <a href="'+BASE+RELEASE+'sitemap.xml">Release sitemap</a> · <a href="'+BASE+RELEASE+'license/">Source and reuse</a></p><ol>'+items+'</ol></section>'
 pages[RELEASE+path+'index.html']=page(title,BASE+RELEASE+path,lang,archive)
licenseBody='<article><h1>Title33 source and reuse</h1><p>'+escape(release['sourceReuseScope'])+'</p><p><a href="https://uscode.house.gov/us/usc/119-154/t17/s105/">17 U.S.C. §105</a> · <a href="https://www.govinfo.gov/about/policies">Government publication policies</a>. Government hosting alone does not license private works.</p><p><a href="'+BASE+RELEASE+'">Fixed source directory</a> · <a href="'+BASE+'">Current source directory</a> · <a href="https://nanalab.kr/world-law-portal/">World law portal</a></p></article>'
pages[RELEASE+'license/index.html']=page('Source and reuse · U.S. Code Title33',BASE+RELEASE+'license/','en',licenseBody)
for name,html in pages.items():put(ROOT/name,html.encode())
for name in ['additions-catalog.json','document-manifest.json']:save(ROOT/name,registry)
def canonical(name):return BASE+('' if name=='index.html' else name[:-10] if name.endswith('/index.html') else name)
def sitemap(urls):return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+escape(u)+'</loc></url>\n' for u in urls)+'</urlset>\n').encode()
urls=[canonical(n) for n in pages];assert len(urls)==len(set(urls))==5912;put(ROOT/'sitemap.xml',sitemap(urls))
fixed=[d['canonicalUrl'] for d in docs]+[BASE+RELEASE+p for p,_ in languages.values()];assert len(set(fixed))==1326;put(ROOT/RELEASE/'sitemap.xml',sitemap(fixed))
counts={'distinctCodeSections':5867,'distinctSourceIdentifiers':5867,'sourceSnapshotRecords':5868,'sourceTitlePackages':8,'codeTitlePackages':8,'appendixPackages':0,'compiledActSections':0,'federalCourtRules':0,'localNormativeBodyDocuments':5803,'sourceExcerptDocuments':65,'tableExcerptDocuments':64,'sourcePreexistingExcerptDocuments':1,'figureExcerptDocuments':0,'localLawDocuments':5868,'localHtmlPages':5912,'sitemapUrls':5912,'immutableReleaseSitemapURLs':5900,'noteContainedSectionsNotCounted':418,'emptyStatusOnlySourceBlocksNotCounted':761,'ruleReferencePlaceholdersNotCounted':0,'externalScheduleReferencesNotCounted':0}
publication={**release['previousPublication'],'counts':counts,'asOf':release['asOf'],'immutableReleaseDirectories':oldDirectories+[{'base':BASE+RELEASE,'sitemapURL':BASE+RELEASE+'sitemap.xml','directoryHTMLPaths':{k:RELEASE+v[0]+'index.html' for k,v in languages.items()},'sourceSnapshots':1322,'codeSectionSnapshots':1322,'compiledActSections':0,'federalCourtRules':0,'sitemapURLs':1326}],'sourceScope':generalScope,'newReleaseScope':release['sourceReuseScope'],'humanLegalReview':False,'currentLegalForceCertified':False}
for n in ['publication.json','publisher-status.json','collection-scope.json']:save(ROOT/n,publication)
save(ROOT/'site-manifest.json',{'repository':'world-law-us-05','pages':{n:sha(h) for n,h in pages.items()},'counts':counts})
for n,d in protected.items():assert sha((ROOT/n).read_bytes())==d['sha256'],'Protected original changed:'+n
sizes=[f.stat().st_size for f in ROOT.rglob('*') if f.is_file()];assert len(pages)==5912 and sum(sizes)<700000000 and max(sizes)<95000000
print(json.dumps({'builtHTML':5912,'sourceSnapshots':5868,'newSourceSnapshots':1322,'newFixedSitemapURLs':1326,'protectedFilesUnchanged':9199,'candidateBytesBeforeNewValidator':sum(sizes),'largestFileBytes':max(sizes),'capacityApprovedForPublication':False,'machineTranslatedBodies':0}),flush=True)
