def build(revs, margin, wacc, g, capex_r, wc_r, da_r=0.015, tax=0.15, roiic=0.12):
    flows=[]; rows=[]; prev=revs[0]
    for i,(rev,m) in enumerate(zip(revs,margin), start=1):
        ebit=rev*m; nopat=ebit*(1-tax); da=rev*da_r; capex=rev*capex_r
        dwc=(rev-(revs[i-2] if i>1 else 17.896))*wc_r
        fcf=nopat+da-capex-dwc
        flows.append({"years": i, "amount": round(fcf*1e8)})
        rows.append((2025+i, round(rev,1), m, round(ebit,2), round(fcf,2)))
    last=revs[-1]*margin[-1]*(1-tax)
    tv=last*(1-g/roiic)/(wacc-g)
    pv=sum(f["amount"]/1e8/(1+wacc)**f["years"] for f in flows)+tv/(1+wacc)**len(flows)
    return rows, flows, dict(tv=round(tv,1), ev=round(pv,1), last_nopat=round(last,2))

base=build([23.0,27.4,32.0,36.8,41.6,46.2,50.3,54.1,57.4,60.2],[.050,.056,.062,.067,.071,.075,.078,.080,.082,.083],0.095,0.025,0.045,0.15)
bull=build([24.5,31.4,39.2,47.8,56.9,66.0,74.6,82.8,90.3,96.6],[.055,.065,.075,.084,.092,.098,.103,.107,.110,.112],0.085,0.030,0.045,0.15)
bear=build([21.0,23.1,24.9,26.4,27.7,28.8,29.7,30.6,31.2,31.8],[.040]*10,0.105,0.020,0.040,0.18)
for n,r in [("bear",bear),("base",base),("bull",bull)]:
    print(n,r[2]); [print("  ",x) for x in r[0]]
nonop=4.97+6.6144+1.0124+1.6309; debt=12.58; mc=110.5585
eq={n:r[2]["ev"]+nonop-debt for n,r in [("bear",bear),("base",base),("bull",bull)]}
for k,v in eq.items(): print(k,round(v,1),f"{v/mc-1:.1%}")
E=0.3*eq["bear"]+0.5*eq["base"]+0.2*eq["bull"]
print("E[V]",round(E,1),f"{E/mc-1:.1%}","cap25",round(eq["base"]*0.75,1))
print("cap30",round(eq["base"]*0.70,1))
# probability sensitivity +-10pt bull
for pb in (0.1,0.2,0.3):
    rest=1-pb; pbase=rest*0.5/0.7; pbear=rest*0.2/0.7
    print("pb",pb,round(pbear*eq["bear"]+pbase*eq["base"]+pb*eq["bull"],1))
