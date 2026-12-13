import urllib.request,urllib.parse,json,time,re,xml.etree.ElementTree as ET
NOISE='("noise-induced hearing loss"[tiab] OR "noise induced hearing loss"[tiab] OR NIHL[tiab] OR ((noise[tiab] OR noisy[tiab]) AND (hearing[tiab] OR audiometr*[tiab] OR deafness[tiab] OR "hearing loss"[tiab])))'
INDIA='(India[tiab] OR Indian[tiab] OR India[mh])'
q=f"{NOISE} AND {INDIA}"
u="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=500&term="+urllib.parse.quote(q)
ids=json.load(urllib.request.urlopen(u,timeout=30))["esearchresult"]["idlist"]
recs=[]
for k in range(0,len(ids),100):
    x=urllib.request.urlopen("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id="+",".join(ids[k:k+100]),timeout=60).read()
    for a in ET.fromstring(x).iter("PubmedArticle"):
        pmid=a.findtext(".//PMID"); ti="".join(a.find(".//ArticleTitle").itertext()) if a.find(".//ArticleTitle") is not None else ""
        ab=" ".join("".join(t.itertext()) for t in a.iter("AbstractText")); yr=a.findtext(".//PubDate/Year") or (a.findtext(".//PubDate/MedlineDate") or "")[:4]
        jr=a.findtext(".//Journal/ISOAbbreviation") or ""
        recs.append(dict(pmid=pmid,year=yr,journal=jr,title=ti,abstract=ab))
    time.sleep(0.5)
json.dump(recs,open("nihl_records.json","w",encoding="utf-8"),ensure_ascii=False,indent=0)
db=lambda t: bool(re.search(r"\d{2,3}(\.\d)?\s*(-|to|–)?\s*\d*\s*dB",t))
occ=lambda t: bool(re.search(r"occupation|worker|industr|factory|mill|mine|miner|traffic police|employee|workplace|textile|steel|drivers|band|musician",t,re.I))
n_db=[r for r in recs if db(r["title"]+" "+r["abstract"])]
print("records",len(recs),"| mention measured dB",len(n_db),"| dB & occupational",sum(occ(r["title"]+r["abstract"]) for r in n_db))
for r in sorted(n_db,key=lambda r:r["year"]):
    if occ(r["title"]+r["abstract"]): print(r["pmid"],r["year"],r["journal"][:22],"|",r["title"][:110])
