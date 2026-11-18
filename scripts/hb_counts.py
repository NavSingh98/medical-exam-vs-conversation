import json,sys,collections
n=0;crit=0;ax=collections.Counter();missing=0
for line in open(sys.argv[1]):
    e=json.loads(line);n+=1
    for r in e["rubrics"]:
        crit+=1
        a=[t.split(":",1)[1] for t in r.get("tags",[]) if t.startswith("axis:")]
        if a: ax[a[0]]+=1
        else: missing+=1
print("conversations",n,"criteria",crit,"avg %.3f"%(crit/n),"no-axis",missing)
for k,v in ax.most_common(): print(k,v,"%.2f%%"%(100*v/crit),"exp500 %.0f"%(v/n*500))
print("exp total 500: %.0f"%(crit/n*500))
c=crit/n*500
for r in (15,50): print(r,"/min: %.2f h per model, %.1f h for 10"%(c/r/60,10*c/r/60))
