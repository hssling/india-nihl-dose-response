import urllib.request,urllib.parse,json,time,sys
def s(q,n=0):
    u="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=%d&term=%s"%(n,urllib.parse.quote(q))
    r=json.load(urllib.request.urlopen(u,timeout=30))["esearchresult"]; time.sleep(0.4); return int(r["count"]), r.get("idlist",[])
def titles(ids):
    if not ids: return []
    u="https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id="+",".join(ids)
    r=json.load(urllib.request.urlopen(u,timeout=30))["result"]; time.sleep(0.4)
    return [(i,r[i].get("pubdate","")[:4],r[i].get("source",""),r[i].get("title","")) for i in ids]
NOISE='("noise-induced hearing loss"[tiab] OR "noise induced hearing loss"[tiab] OR NIHL[tiab] OR ((noise[tiab] OR noisy[tiab]) AND (hearing[tiab] OR audiometr*[tiab] OR deafness[tiab] OR "hearing loss"[tiab])))'
INDIA='(India[tiab] OR Indian[tiab] OR India[mh])'
OCC='(occupational[tiab] OR worker*[tiab] OR industr*[tiab] OR factory[tiab] OR mill[tiab] OR mine*[tiab] OR traffic police[tiab] OR workplace[tiab] OR employees[tiab])'
print("all noise+hearing India:", s(f"{NOISE} AND {INDIA}")[0])
print("+ occupational:", s(f"{NOISE} AND {INDIA} AND {OCC}")[0])
n,ids=s(f"{NOISE} AND {INDIA} AND (meta-analysis[pt] OR systematic review[pt] OR meta-analy*[ti] OR systematic review[ti])",50)
print("\nexisting reviews:",n)
for t in titles(ids): print(" ",t)
n,ids=s(f"{NOISE} AND (meta-analysis[ti] OR systematic review[ti]) AND (dose-response[tiab] OR exposure-response[tiab] OR dBA[tiab] OR LAeq[tiab])",30)
print("\nglobal dose-response reviews:",n)
for t in titles(ids): print(" ",t)
