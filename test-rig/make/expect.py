"""Push to expect from each outlet, from the flow runs (flow.py) and the simulated pump. Nothing here is measured.
usage: expect.py CASES_FOLDER   reads f_fishtail, f_old, f_plain /res.json and writes ../results/expected-push.json"""
import sys,os,json,numpy as np
H=os.path.dirname(os.path.abspath(__file__));F=sys.argv[1];Q0=2.95                                       # L/s in the flow runs
# the new blades at 2.95 L/s, from simulator/pumps (spinning-blade flow runs): speed in 1000 rpm, lift in m, shaft power in W
N=np.array([5.7,6.5]);HEAD=np.array([.728,1.348]);SHAFT=np.array([35.07,60.51]);MC=.7125;LOSS=(.60,.80)   # motor and controller pass on 71% (assumed), could be 60 to 80%
phi=Q0/N;psi=HEAD/N**2;cp=SHAFT/N**3
def at(r,W,mc=MC):
    """W watts from the battery -> speed, flow, push. The outlet asks for lift = k Q^2, the pump gives a straight line between its two runs"""
    k=r["Pw"]/(9810*r["Q"])/Q0**2;s=(psi[1]-psi[0])/(phi[1]-phi[0]);a,b,c=k,-s,-(psi[0]-s*phi[0]);f=(-b+(b*b-4*a*c)**.5)/(2*a);P=cp[0]+(cp[1]-cp[0])*(f-phi[0])/(phi[1]-phi[0])
    n=(W*mc/P)**(1/3);q=f*n;return dict(rpm=round(1000*n),flow_Ls=round(q,2),push_g=round(r["T"]*(q/Q0)**2/9.81*1000),phi=round(f,3),pump_eff=round(k*q*q*9810*q*1e-3/(P*n**3),3))
if __name__=="__main__":
    R={n:json.load(open(f"{F}/f_{n}/res.json")) for n in("fishtail","old","plain")};out={"note":"simulated and calculated, not measured","inside range of pump runs, phi":[round(min(phi),3),round(max(phi),3)],"cases":{}}
    for n,r in R.items():
        o=dict(run=dict(flow_Ls=Q0,push_N=round(r["T"],2),pump_water_W=round(r["Pw"],1),jet_W=round(.5*(Q0*1e-3)**3/1049.3e-6**2*1000,1)));lever=(450+(19 if n!="plain" else 0))/450
        for W in(20,40,58):
            a=at(r,W);lo,hi=(at(r,W,m)["push_g"] for m in LOSS);o[f"{W} W"]={**a,"scale_g":round(a["push_g"]*lever/10)*10,"scale_low_g":round(lo*lever/10)*10,"scale_high_g":round(hi*lever/10)*10}
        out["cases"][n]=o;print(n,json.dumps(o))
    for n in("old","plain"):print("fishtail against",n,round(out["cases"]["fishtail"]["40 W"]["push_g"]/out["cases"][n]["40 W"]["push_g"],3))
    os.makedirs(H+"/../results",exist_ok=True);json.dump(out,open(H+"/../results/expected-push.json","w"),indent=1)
