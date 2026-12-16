import json

def run(rev0, growth, margins, tax, da, capex, dwc, wacc, g, roic_t, years=10):
    rev=[]; r=rev0
    for gr in growth:
        r*=1+gr; rev.append(r)
    fcff=[]
    for i in range(years):
        m=margins[min(i,len(margins)-1)]
        ebit=rev[i]*m
        nopat=ebit*(1-tax)
        f=nopat+rev[i]*da-rev[i]*capex-rev[i]*dwc
        fcff.append(f)
    pv=sum(f/(1+wacc)**(i+1) for i,f in enumerate(fcff))
    nopat_t=rev[-1]*margins[-1]*(1-tax)
    next_cf=nopat_t*(1+g)*(1-g/roic_t)
    tv=next_cf/(wacc-g)
    pvtv=tv/(1+wacc)**years
    ev=pv+pvtv
    return dict(rev=rev,fcff=fcff,pv=pv,next_cf=next_cf,tv=tv,pvtv=pvtv,ev=ev,tv_share=pvtv/ev,nopat_t=nopat_t)

sc={}
# bear
sc['bear']=run(1205.0,[-0.01,0.0,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01],
   [0.088,0.085,0.082,0.080],0.20,0.039,0.035,0.0,0.073,0.010,0.12)
# base
sc['base']=run(1205.0,[0.040,0.035,0.032,0.030,0.028,0.025,0.025,0.025,0.025,0.025],
   [0.101,0.102,0.103,0.104,0.105,0.105],0.18,0.038,0.034,-0.002,0.068,0.020,0.20)
# bull
sc['bull']=run(1205.0,[0.060,0.050,0.045,0.042,0.040,0.035,0.035,0.035,0.035,0.035],
   [0.106,0.109,0.112,0.114,0.115,0.115],0.17,0.038,0.034,-0.002,0.064,0.025,0.22)

adj=dict(net_cash={'bear':180.0,'base':240.0,'bull':260.0},
         invest={'bear':70.0,'base':78.4,'bull':78.4},
         minority={'bear':37.0,'base':37.0,'bull':37.0})
probs={'bear':0.25,'base':0.50,'bull':0.25}
mc=2133.54
equity={}
for k,v in sc.items():
    eq=v['ev']+adj['net_cash'][k]+adj['invest'][k]-adj['minority'][k]
    equity[k]=eq
    print(k, 'EV %.1f'%v['ev'], 'equity %.1f'%eq, 'TVshare %.2f'%v['tv_share'],
          'upside %.1f%%'%((eq/mc-1)*100), '2027rev %.0f'%v['rev'][0], 'FCFF27 %.1f'%v['fcff'][0], 'FCFF36 %.1f'%v['fcff'][-1], 'next %.1f'%v['next_cf'])
w=sum(probs[k]*equity[k] for k in equity)
print('weighted %.1f, exp ret %.1f%%'%(w,(w/mc-1)*100))
for dp in (-0.1,0.1):
    p=dict(probs); p['bull']+=dp; p['bear']-=dp
    ww=sum(p[k]*equity[k] for k in equity)
    print('bull%+dpt -> %.1f, %.1f%%'%(dp*100,ww,(ww/mc-1)*100))
for dv in (-0.2,0.2):
    ww=sum(probs[k]*equity[k]*(1+dv) for k in equity)
    print('value%+d%% -> %.1f, %.1f%%'%(dv*100,ww,(ww/mc-1)*100))
# implied p* for base given bear/bull fixed
pstar=(mc-probs['bear']*equity['bear']-probs['bull']*equity['bull'])/equity['base']
print('implied base prob %.3f'%pstar)
# WACC sensitivity base
for wacc in (0.058,0.063,0.068,0.073,0.078):
    r=run(1205.0,[0.040,0.035,0.032,0.030,0.028,0.025,0.025,0.025,0.025,0.025],
      [0.101,0.102,0.103,0.104,0.105,0.105],0.18,0.038,0.034,-0.002,wacc,0.020,0.20)
    eq=r['ev']+adj['net_cash']['base']+adj['invest']['base']-adj['minority']['base']
    print('wacc %.3f -> equity %.1f, %.1f%%'%(wacc,eq,(eq/mc-1)*100))
# margin -0.8pt
r=run(1205.0,[0.040,0.035,0.032,0.030,0.028,0.025,0.025,0.025,0.025,0.025],
   [0.093,0.094,0.095,0.096,0.097,0.097],0.18,0.038,0.034,-0.002,0.068,0.020,0.20)
print('margin-0.8 -> %.1f, %.1f%%'%(r['ev']+281.4,(r['ev']+281.4)/mc-1))
# 3-year constant multiple return
for mult in (18,21,24):
    np28=113.0
    divs=0.75*(100.5+107+113)
    end=mc*np28/ (mc/1)  # placeholder
    end=np28*mult
    tot=end+divs
    irr=(tot/mc)**(1/3)-1
    print('mult %d -> end %.0f, divs %.0f, irr %.1f%%'%(mult,end,divs,irr*100))
json.dump({'scen':{k:{'ev':v['ev'],'fcff':v['fcff'],'rev':v['rev'],'next':v['next_cf'],'tv':v['tv'],'pvtv':v['pvtv'],'pv':v['pv']} for k,v in sc.items()},'equity':equity,'weighted':w},open('model_out.json','w'),indent=1)
