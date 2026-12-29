"""Turn the finished nozzle runs into push on the same battery power, and write ../results/nozzles/summary.json. usage: collect.py [WATTS=350]
Two runs of a shape (still and 1 m/s, both at 17.7 L/s) are read as straight lines in boat speed / flow, then the flow is set so that the battery gives exactly WATTS."""
import json,glob,os,sys,numpy as np
from scipy.optimize import brentq
H=os.path.dirname(os.path.abspath(__file__));O=H+"/../results/nozzles";Q0=17.7e-3;
def R(f):
    """a run's result, with push and power read from its last 100 steps"""
    r=json.load(open(f))
    if 'histP' in r and 'geo' in r:h,p=np.array(r['hist'][-5:]),np.array(r['histP'][-5:]);r.update(T=float(np.median(h)),Pw=float(np.median(p)),spreadT=float(np.ptp(h)/np.median(h)),spreadP=float(np.ptp(p)/np.median(p)))
    return r
def blade(N,gap=True):
    """share of shaft power that ends up in the water, for a pump N to the ring: simulated (blades_*.json), against 60% for the six"""
    if N==6:return R(O+"/../pumps/blades/A57.json")['eff']
    f=f"{O}/blades_{N}{'g' if gap else ''}.json";return R(f)['eff'] if os.path.exists(f) else np.nan
motor=lambda N:.95*(1-.25*(N/6)**.5)                                              # ESTIMATE, not a run: a smaller motor of the same make wastes a bigger share, in step with 1/size. Controller 95%
def battery(N):return .43*blade(N)/blade(6)*motor(N)/motor(6)                      # battery to water: 43% for the six pumps, as in the main README
def push(a,b,W,U):
    """a, b: the still and the moving run. Push at boat speed U with W watts in the water"""
    x=np.array([a['U'],b['U']])/Q0;t=np.array([a['T'],b['T']])/Q0**2;p=np.array([a['Pw'],b['Pw']])/Q0**3;f=lambda y,v:y[0]+(y[1]-y[0])*(v-x[0])/(x[1]-x[0])
    q=brentq(lambda q:f(p,U/q)*q**3-W,.004,.05);return f(t,U/q)*q*q,q
if __name__=="__main__":
    W=float(sys.argv[1]) if len(sys.argv)>1 else 350.;out=[]
    for f in sorted(glob.glob(O+"/*_u10.json")):
        n=os.path.basename(f)[:-9];a=R(f);g=f"{O}/{n}_u100.json";N=int(a['geo']['N'])
        if not os.path.exists(g):print(f"{n:12s} still only: push {a['T']:.1f} power {a['Pw']:.1f} push/power^2/3 {a['T']/a['Pw']**(2/3):.3f}");continue
        b=R(g);same=[push(a,b,.43*W,u) for u in(0.,1.)];own=[push(a,b,battery(N)*W,u)[0] for u in(0.,1.)] if N==6 or np.isfinite(battery(N)) else [None]*2
        r=dict(n=n,pumps=N,jets=int(a['geo'].get('n',N)),bore=2*a['geo']['Rt'],tail=a['geo'].get('Lm'),battery_to_water=None if own[0] is None else round(battery(N),3),same_loss=[round(s[0],1) for s in same],own_loss=[o and round(o,1) for o in own],flow_Ls=[round(s[1]*1e3,1) for s in same],run_push=[a['T'],b['T']],run_power=[a['Pw'],b['Pw']],far=[a['far'],b['far']],spread=[max(a['spreadT'],a['spreadP']),max(b['spreadT'],b['spreadP'])],cells=a['cells']);out.append(r)
        print(f"{n:12s} {N:2d} pumps {r['jets']:2d} jets bore {r['bore']:.0f} tail {r['tail']}: on {W:.0f} W, pumps as good as the six {r['same_loss']}, with small-pump losses {r['own_loss']} | run push {a['T']:.1f}/{b['T']:.1f} power {a['Pw']:.0f}/{b['Pw']:.0f} spread {r['spread'][0]:.3f}/{r['spread'][1]:.3f}")
    json.dump(out,open(O+"/summary.json","w"),indent=1)
