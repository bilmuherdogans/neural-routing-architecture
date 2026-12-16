import json, collections, glob, sys
rows=[json.loads(open(f).read()) for f in glob.glob(sys.argv[1]+"/*.json")]
g=collections.defaultdict(list)
for r in rows: g[r["name"]].append(r)
for k in sorted(g):
    rs=g[k]; f=lambda key: round(sum(r[key] for r in rs)/len(rs),3)
    print(k, len(rs), "concepts",f("concepts"),"DCR",f("DCR"),"dup",f("dup_final"),"cats",f("cats"),"acc",f("acc"),"acc_len",f("acc_len"),"V",f("V"),"t",f("time"))
