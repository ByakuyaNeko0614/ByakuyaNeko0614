import os,json,datetime,collections,html,pathlib,urllib.request,urllib.parse
U="ByakuyaNeko0614"
P=pathlib.Path("assets")
def api(path,token,body=None):
    h={"User-Agent":"profile-graphics","Accept":"application/vnd.github+json"}
    if token: h["Authorization"]="Bearer "+token
    if body is not None: h["Content-Type"]="application/json"
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com"+path,data=json.dumps(body).encode() if body is not None else None,headers=h),timeout=40) as r: return json.load(r)
def t(x,y,s,size=13,color="#777777",weight="400",anchor="start"):
    cls=' class="muted"' if color=="#777777" else (' class="primary"' if color=="#555555" else "")
    return f'<text{cls} x="{x}" y="{y}" font-family="Comic Sans MS, Comic Sans, Chalkboard SE, cursive, sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{html.escape(str(s))}</text>'
def svg(h,b,w=860):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>@media(prefers-color-scheme:dark){{.muted{{fill:#a3a3a3}}.primary{{fill:#d0d0d0}}}}</style><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="5" fill="#888888" fill-opacity=".067" stroke="#888888" stroke-opacity=".2"/>{b}</svg>'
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
    b=t(24,32,"GitHub",19,"#555555","600")
    b+=t(396,31,"Last 12 months",11,anchor="end")
    metrics=[("Total contributions",f"{sum(counts):,}"),("Active days",sum(n>0 for n in counts)),("Current streak",str(current)+" days"),("Longest streak",str(best)+" days")]
    for i,(label,val) in enumerate(metrics):
        y=64+i*29
        b+=f'<circle cx="30" cy="{y-5}" r="3" fill="#8d91af"/>'
        b+=t(44,y,label,13,"#777777","500")+t(396,y,val,14,"#555555","600","end")
    b+=t(24,188,"Contribution calendar",10)
    activity=svg(205,b,420)
    b=t(24,33,"Contribution landscape",19,"#555555","600")
    b+=t(836,32,"Last 12 months",11,anchor="end")
    peak=max(1,max(counts))
    colors=["#888888","#a7a9bd","#9299bb","#7888ad","#596b9b"]
    points=[]
    for i,w in enumerate(weeks):
        for d in w["contributionDays"]:
            j=(datetime.date.fromisoformat(d["date"]).weekday()+1)%7
            n=d["contributionCount"]
            x=32+i*13.5+j*12
            y=191+i*1.1-j*10
            h=2+70*(n/peak)**.65 if n else 1.5
            lv=min(4,1+int(3*(n/peak)**.5)) if n else 0
            points.append((y,x,h,lv))
    for y,x,h,lv in sorted(points):
        z=y-h
        c=colors[lv]
        op=".23" if lv==0 else ".96"
        b+=f'<g opacity="{op}"><path d="M{x},{z} l7,-4 l7,4 l-7,4 Z" fill="{c}"/><path d="M{x},{z} l7,4 v{h} l-7,-4 Z" fill="{c}"/><path d="M{x+7},{z+4} l7,-4 v{h} l-7,4 Z" fill="#505974" opacity=".65"/></g>'
    b+=t(24,274,"Daily contributions",11)
    for i,col in enumerate(colors):
        b+=f'<rect x="{722+i*13}" y="263" width="10" height="10" rx="2" fill="{col}" opacity="{.23 if i==0 else .95}"/>'
    b+=t(711,272,"Less",10,anchor="end")+t(792,272,"More",10)
    landscape=svg(291,b)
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
    b=t(24,32,"Most used languages",19,"#555555","600")
    total=sum(c.values())
    items=c.most_common(7)
    other=total-sum(n for _,n in items)
    if other: items.append(("Other",other))
    lang_colors={"JavaScript":"#f1e05a","HTML":"#e34c26","CSS":"#663399","C++":"#f34b7d","Python":"#3572a5","TypeScript":"#3178c6","Dart":"#00b4ab","Shell":"#89e051","Other":"#888888"}
    palette=["#a7a9bd","#7686ac","#b4a3d5","#79a7a3","#d5ad83","#a3b582","#bd8eaa","#9293ac"]
    x=24
    b+='<defs><clipPath id="langbar"><rect x="24" y="48" width="372" height="10" rx="5"/></clipPath></defs><g clip-path="url(#langbar)">'
    for i,(lang,n) in enumerate(items):
        w=372*n/total
        col=lang_colors.get(lang,palette[i])
        b+=f'<rect x="{x}" y="48" width="{w}" height="10" fill="{col}"/>'
        x+=w
    b+='</g>'
    for i,(lang,n) in enumerate(items):
        x=24+(i%2)*190
        y=82+(i//2)*27
        col=lang_colors.get(lang,palette[i])
        short=lang if len(lang)<=15 else lang[:13]+"…"
        b+=f'<circle cx="{x+4}" cy="{y-4}" r="4" fill="{col}"/>'
        b+=t(x+15,y,short,12,"#555555","500")+t(x+175,y,f"{100*n/total:.1f}%",11,anchor="end")
    if not total: b+=t(24,94,"No language data available.")
    b+=t(24,188,("Public + authorized private" if lt else "Public repositories")+" · by source bytes",10)
    for name,content in [("github-stats",activity),("contribution-landscape",landscape),("top-languages",svg(205,b,420))]:
        (P/(name+".svg")).write_text(content,encoding="utf-8")
if __name__=="__main__":
    try: main()
    except Exception: raise SystemExit("Profile update failed; check GitHub API and token access.")
