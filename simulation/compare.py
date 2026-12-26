import numpy as np, json
from scipy.optimize import brentq
Q0=.0177
R=dict(U=[.1,1,1.5],T=[47.5,26.1,14.6],P=[86.3,67.9,63.6])
J=dict(U=[.1,1,1.5],T=[67.5,52.0,43.16],P=[150.6,137.8,129.4])
def fit(d):
    r=np.array(d['U'])/Q0
    return np.polyfit(r,np.array(d['T'])/Q0**2,2),np.polyfit(r,np.array(d['P'])/Q0**3,2)
def at(d,P,V):
    f,g=fit(d);h=lambda Q:Q**3*np.polyval(g,V/Q)-P
    lo=max(V/(1.5/Q0)*1.0,1e-3)
    try: Q=brentq(h,lo,.05)
    except ValueError: return np.nan,np.nan
    return Q**2*np.polyval(f,V/Q),Q
if __name__=="__main__":
    for P in(86.3,150.6):
        print("water power",P)
        for V in(.1,.5,1,1.25,1.5):
            a,qa=at(R,P,V);b,qb=at(J,P,V)
            print(f"{V} m/s ring {a:.1f} N (Q {qa*1e3:.1f}) jet {b:.1f} N (Q {qb*1e3:.1f}) ratio {a/b:.2f}; useful% ring {a*V/P*100:.0f} jet {b*V/P*100:.0f}")
