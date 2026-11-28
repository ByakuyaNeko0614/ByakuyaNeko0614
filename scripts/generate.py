import os,json,datetime,collections,html,pathlib,urllib.request,urllib.parse
U="ByakuyaNeko0614"
P=pathlib.Path("assets")
def api(path,token,body=None):
    h={"User-Agent":"profile-graphics","Accept":"application/vnd.github+json"}
    if token: h["Authorization"]="Bearer "+token
    if body is not None: h["Content-Type"]="application/json"
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com"+path,data=json.dumps(body).encode() if body is not None else None,headers=h),timeout=40) as r: return json.load(r)
def t(x,y,s,size=13,color="#aaa8c1"):
    return f'<text x="{x}" y="{y}" font-family="Verdana,sans-serif" font-size="{size}" fill="{color}">{html.escape(str(s))}</text>'
def svg(h,b):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="860" height="{h}" viewBox="0 0 860 {h}"><rect x="1" y="1" width="858" height="{h-2}" rx="14" fill="#171724" stroke="#403951"/>{b}</svg>'
def main():
    gh=os.environ.get("GH_TOKEN","")
    ct=os.environ.get("CONTRIBUTION_TOKEN") or gh
    lt=os.environ.get("LANGUAGE_TOKEN","")
    q='query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    r=api("/graphql",ct,{"query":q,"variables":{"u":U}})
    if r.get("errors"): raise RuntimeError()
    weeks=r["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days=[d for w in weeks for d in w["contributionDays"]]
    counts=[d["contributionCount"] for d in days]
    best=run=0
    for n in counts:
        run=run+1 if n else 0
        best=max(best,run)
    current=0
    for n in reversed(counts[:-1] if counts[-1]==0 else counts):
        if not n: break
        current+=1
    b=t(24,32,"DEVELOPMENT ACTIVITY · LAST YEAR",15,"#b5a4ff")
    for i,(label,val) in enumerate([("Contributions",sum(counts)),("Active days",sum(n>0 for n in counts)),("Current streak",str(current)+" d"),("Longest streak",str(best)+" d")]):
        x=24+i*210
        b+=t(x,72,val,25,"#f0efff")+t(x,94,label,11)
    b+=t(24,125,"LAST 30 DAYS",11)
    recent=counts[-30:]
    for i,n in enumerate(recent):
        h=max(2,76*n/max(1,max(recent)))
        b+=f'<rect x="{24+i*27}" y="{218-h}" width="20" height="{h}" rx="3" fill="{("#b5a4ff" if n else "#28283b")}"/>'
    activity=svg(240,b)
    b=t(24,29,"CONTRIBUTION LANDSCAPE",15,"#b5a4ff")
    peak=max(1,max(counts))
    colors=["#28283b","#49406b","#6e57a8","#9276e1","#c2b1ff"]
    points=[]
    for i,w in enumerate(weeks):
        for d in w["contributionDays"]:
            j=(datetime.date.fromisoformat(d["date"]).weekday()+1)%7
            n=d["contributionCount"]
            x=25+i*14+j*10
            y=160-j*10
            h=1+55*(n/peak)**.55 if n else 1
            lv=min(4,1+int(3*(n/peak)**.5)) if n else 0
            points.append((y,x,h,lv))
    for y,x,h,lv in sorted(points):
        z=y-h
        b+=f'<path d="M{x},{z} l8,-4 l8,4 l-8,4 Z" fill="{colors[lv]}"/><path d="M{x},{z} l8,4 v{h} l-8,-4 Z" fill="{colors[max(0,lv-1)]}"/><path d="M{x+8},{z+4} l8,-4 v{h} l-8,4 Z" fill="{colors[lv]}" opacity=".7"/>'
    landscape=svg(205,b+t(24,191,"Height = contribution count",11))
    c=collections.Counter()
    page=1
    while True:
        endpoint="/user/repos?affiliation=owner&visibility=all" if lt else f"/users/{U}/repos?type=owner"
        repos=api(endpoint+f"&per_page=100&page={page}",lt or gh)
        for repo in repos:
            if repo["owner"]["login"].lower()!=U.lower() or repo["fork"] or repo["name"].lower()==U.lower(): continue
            c.update(api(f'/repos/{U}/{urllib.parse.quote(repo["name"],safe="")}/languages',lt or gh))
        if len(repos)<100: break
        page+=1
    b=t(24,32,"LANGUAGE DISTRIBUTION",15,"#b5a4ff")
    total=sum(c.values())
    items=c.most_common(7)
    other=total-sum(n for _,n in items)
    if other: items.append(("Other",other))
    palette=["#9a89ee","#76c6e0","#f1bb83","#7fd5b2","#e6a2cf","#b7b6ed","#d3d494","#9293ac"]
    x=24
    for i,(lang,n) in enumerate(items):
        w=812*n/total
        b+=f'<rect x="{x}" y="49" width="{w}" height="15" fill="{palette[i]}"/>'
        x+=w
        b+=t(24+(i%4)*207,94+(i//4)*26,f"{lang} {100*n/total:.1f}%",11,palette[i])
    if not total: b+=t(24,94,"No language data available.")
    b+=t(24,151,("Public + authorized private" if lt else "Public")+" owned repositories · by source bytes",11)
    for name,content in [("activity",activity),("contributions",landscape),("languages",svg(167,b))]:
        (P/(name+".svg")).write_text(content,encoding="utf-8")
if __name__=="__main__":
    try: main()
    except Exception: raise SystemExit("Profile update failed; check GitHub API and token access.")
