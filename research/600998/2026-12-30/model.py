import json

# 亿元
REV={'FY2021':1224.07,'FY2022':1404.24,'FY2023':1501.40,'FY2024':1518.10,'FY2025':1613.90}
COGS={'FY2021':1125.70,'FY2022':1294.76,'FY2023':1380.29,'FY2024':1399.68,'FY2025':1488.40}
OP={'FY2021':35.93,'FY2022':28.53,'FY2023':30.23,'FY2024':36.35,'FY2025':33.06}
PBT={'FY2021':33.63,'FY2022':28.38,'FY2023':29.91,'FY2024':36.37,'FY2025':32.90}
TAX={'FY2021':7.55,'FY2022':5.53,'FY2023':7.01,'FY2024':8.51,'FY2025':8.80}
NI={'FY2021':26.08,'FY2022':22.86,'FY2023':22.90,'FY2024':27.86,'FY2025':24.10}
NIP={'FY2021':24.48,'FY2022':20.85,'FY2023':21.74,'FY2024':25.07,'FY2025':22.55}
FIN={'FY2021':10.98,'FY2022':11.34,'FY2023':11.79,'FY2024':11.63,'FY2025':9.42}
TA={'FY2021':859.36,'FY2022':922.72,'FY2023':927.89,'FY2024':1023.96,'FY2025':1164.07}
TL={'FY2021':588.63,'FY2022':635.87,'FY2023':633.12,'FY2024':688.03,'FY2025':795.40}
EQ={'FY2021':234.09,'FY2022':246.40,'FY2023':239.83,'FY2024':272.43,'FY2025':285.55}
MI={'FY2021':36.64,'FY2022':40.46,'FY2023':54.94,'FY2024':63.50,'FY2025':83.13}
CASH={'FY2021':147.02,'FY2022':171.76,'FY2023':169.49,'FY2024':173.90,'FY2025':188.14}
FVT={'FY2021':35.97,'FY2022':3.20,'FY2023':0.90,'FY2024':9.72,'FY2025':1.06}
STD={'FY2021':125.55,'FY2022':114.93,'FY2023':101.22,'FY2024':99.36,'FY2025':114.65}
CUR={'FY2021':18.70,'FY2022':5.33,'FY2023':21.20,'FY2024':15.76,'FY2025':11.30}
LTD={'FY2021':23.79,'FY2022':29.80,'FY2023':23.36,'FY2024':10.18,'FY2025':16.43}
OTH={'FY2021':6.12,'FY2022':2.72,'FY2023':1.92,'FY2024':1.80,'FY2025':2.99}
CFO={'FY2021':34.59,'FY2022':39.86,'FY2023':47.48,'FY2024':30.83,'FY2025':34.41}
CAPEX={'FY2021':13.86,'FY2022':12.43,'FY2023':10.49,'FY2024':9.75,'FY2025':14.02}
DA={'FY2021':5.47,'FY2022':6.26,'FY2023':6.77,'FY2024':7.43,'FY2025':6.80}
AR={'FY2021':264.06,'FY2022':275.76,'FY2023':247.20,'FY2024':294.77,'FY2025':288.51}
INV={'FY2021':155.17,'FY2022':172.13,'FY2023':201.14,'FY2024':228.51,'FY2025':302.54}
PRE={'FY2021':41.45,'FY2022':59.37,'FY2023':41.29,'FY2024':54.23,'FY2025':75.19}
AP={'FY2021':341.58,'FY2022':392.95,'FY2023':401.01,'FY2024':465.10,'FY2025':540.75}
INVEST={'FY2021':1.71,'FY2022':2.98,'FY2023':0.32,'FY2024':12.85,'FY2025':10.00}

def nwc(y): return AR[y]+INV[y]+PRE[y]-AP[y]
def ibd(y): return STD[y]+CUR[y]+LTD[y]+OTH[y]
def ic(y): return EQ[y]+MI[y]+ibd(y)-CASH[y]-FVT[y]
def ebit(y): return PBT[y]+FIN[y]
def taxrate(y): return TAX[y]/PBT[y]
def nopat(y): return ebit(y)*(1-taxrate(y))

ratio={}
for y in REV:
    ratio[y]=dict(revenue=REV[y],gross=(REV[y]-COGS[y])/REV[y],net=NIP[y]/REV[y],
      debt_to_assets=TL[y]/TA[y],cfo=CFO[y],op_margin=OP[y]/REV[y])
# ROE avg
for i,y in enumerate(['FY2022','FY2023','FY2024','FY2025'],start=2):
    prev=list(REV)[i-1]; ratio[y]['roe']=NIP[y]/((EQ[prev]+EQ[y])/2)
ratio['FY2021']['roe']=NIP['FY2021']/((222.0+EQ['FY2021'])/2)  # 期初权益按可得口径估算，正文注明
for y in ['FY2021','FY2022','FY2023','FY2024','FY2025']:
    ratio[y]['roic']=nopat(y)/((ic(y)+(ic(list(REV)[max(0,list(REV).index(y)-1)]) if y!='FY2021' else 200.0))/2)
ratio['FY2025']['incremental_roic']=(nopat('FY2025')-nopat('FY2021'))/(ic('FY2025')-ic('FY2021'))
ratio['FY2025']['nwc']=nwc('FY2025'); ratio['FY2025']['ic']=ic('FY2025')
print(json.dumps({k:round(v,4) if isinstance(v,float) else v for k,v in ratio['FY2025'].items()},ensure_ascii=False))
for y in REV: print(y, {k:(round(v,4) if isinstance(v,float) else v) for k,v in ratio[y].items()})

# --------- FCFF 三情景 ----------
PRICE=5.34; SHARES=5.042470234e9; MCAP=PRICE*SHARES/1e8   # 亿元
REV0=1752.9   # FY2026E
CASH0=220.30; DEBT0=STD and None
DEBT0=145.40  # 2025 有息
DEBT_Q3=140.58+7.90+15.95+3.00+6.06
MI0=93.70; NONOP=32.33
SC={
 'bear':dict(path=[0.05,0.045,0.04,0.035,0.03,0.025,0.02,0.02,0.02,0.02],ebit0=0.0155,ebitT=0.0155,wacc=0.078,term=0.010,nwc=0.10,prob=0.30),
 'base':dict(path=[0.075,0.07,0.06,0.055,0.05,0.045,0.04,0.035,0.03,0.03],ebit0=0.0172,ebitT=0.0185,wacc=0.068,term=0.015,nwc=0.08,prob=0.50),
 'bull':dict(path=[0.09,0.085,0.075,0.07,0.065,0.06,0.05,0.045,0.04,0.04],ebit0=0.0180,ebitT=0.0220,wacc=0.060,term=0.020,nwc=0.06,prob=0.20),
}
TAXR=0.25
def run(s):
    rev=REV0; rows=[]; pv=0.0
    for i,g in enumerate(s['path'],start=1):
        prev=rev; rev=prev*(1+g)
        t=(i-1)/9
        ebit=rev*(s['ebit0']+(s['ebitT']-s['ebit0'])*t)
        nopat=ebit*(1-TAXR)
        da=rev*0.0042; capex=rev*0.0075; dnwc=(rev-prev)*s['nwc']
        fcff=nopat+da-capex-dnwc
        df=1/(1+s['wacc'])**i
        pv+=fcff*df
        rows.append(dict(year=i,revenue=round(rev,2),ebit_margin=round(ebit/rev,4),fcff=round(fcff,2),discount=round(fcff*df,2)))
    terminal_next=rows[-1]['fcff']*(1+s['term'])
    tv=terminal_next/(s['wacc']-s['term'])
    pvtv=tv/(1+s['wacc'])**10
    ev=pv+pvtv
    equity=ev+ (CASH0 if False else 0.0)
    return dict(rows=rows,pv_explicit=round(pv,2),terminal_next=round(terminal_next,2),tv=round(tv,2),pv_tv=round(pvtv,2),ev=round(ev,2))
out={}
for k,s in SC.items():
    r=run(s)
    r['equity']=round(r['ev']+CASH0-DEBT0-MI0+NONOP,2)
    r['wacc']=s['wacc']; r['term']=s['term']; r['prob']=s['prob']; r['ebit0']=s['ebit0']; r['ebitT']=s['ebitT']; r['nwc']=s['nwc']
    out[k]=r
    print(k,'EV',r['ev'],'EQ',r['equity'])
w=sum(out[k]['equity']*SC[k]['prob'] for k in out)
print('weighted equity',round(w,2),'mktcap',round(MCAP,2),'base vs mcap',round(out['base']['equity']/MCAP-1,4))
req=0.30; cap=out['base']['equity']*(1-req)
print('max watch',round(cap,2),'price above cap',round(MCAP/cap-1,4),'real margin',round(1-MCAP/out['base']['equity'],4))
# 隐含胜率：期望值=市值 → 按 bear/base/bull 概率比例缩放（保持 base 权重比例）
pb=SC['bear']['prob']; pba=SC['base']['prob']; pu=SC['bull']['prob']
# 解 p*: (p_bear*BE + p_base*BA + p_bull*BU) = mcap，保持相对比例
tot=pb+pba+pu
def solve():
    lo,hi=0.0,1.0
    for _ in range(200):
        mid=(lo+hi)/2
        val=mid*(pb/tot*out['bear']['equity']+pba/tot*out['base']['equity']+pu/tot*out['bull']['equity'])+(1-mid)*0
        if val>MCAP: hi=mid
        else: lo=mid
    return mid
pstar=solve()
print('p* (all scenarios scaled)',round(pstar,4))
# 更直观：让基准情景成立概率 p，其余按 bear/bull 原比例
print('p* base-only', round((MCAP-out['bear']['equity'])/(out['base']['equity']-out['bear']['equity']),4))
# 反向 DCF：求终值后首期现金流使 equity=MCAP
def eq_from_cf(cf):
    r=run(SC['base']); ratio_cf=cf/r['terminal_next']
    pv=sum(x['discount'] for x in r['rows'])*ratio_cf
    tv=cf/(SC['base']['wacc']-SC['base']['term'])
    return pv+tv/(1+SC['base']['wacc'])**10+CASH0-DEBT0-MI0+NONOP
lo,hi=1.0,200.0
for _ in range(200):
    mid=(lo+hi)/2
    if eq_from_cf(mid)<MCAP: lo=mid
    else: hi=mid
print('reverse next CF',round(mid,2),'base next CF',out['base']['terminal_next'])
# 敏感性网格（基准现金流，改 WACC 与永续增速）
def val(wacc,g):
    r=run(dict(SC['base'],wacc=wacc,term=g))
    return round(r['ev']+CASH0-DEBT0-MI0+NONOP,1)
grid=[]
for dr in [-0.025,-0.01,0,0.015,0.03]:
    row=[]
    for dg in [-0.005,-0.0025,0,0.0025,0.005]:
        row.append(val(SC['base']['wacc']+dr, 0.015+dg))
    grid.append(dict(wacc=round(SC['base']['wacc']+dr,4),values=row))
print(json.dumps(grid))
# OE DCF
oe=25.32
oe_dcf=oe*1.015/(0.068-0.015)
print('OE',round(oe,2),'OE DCF',round(oe_dcf,2))
json.dump(dict(ratio=ratio,scenarios=out,weighted=w,mcap=MCAP,max_watch=cap,pstar=pstar,reverse_cf=round(mid,2),grid=grid,oe=round(oe,2),oe_dcf=round(oe_dcf,2),debt0=DEBT0,debt_q3=DEBT_Q3,cash0=CASH0,mi0=MI0,nonop=NONOP,rev0=REV0,price=PRICE,shares=SHARES),open('model_out.json','w'),ensure_ascii=False,indent=1)
