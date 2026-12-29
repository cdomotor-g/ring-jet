"""Draw a motor from behind as a shaded solid, by scattering points over its skin. usage: view3d.py OUT.png '{"N":12}' ['{"N":8}' ...]  (one picture per shape, side by side)"""
import sys,json,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from nozzle import *
from PIL import Image
from scipy.ndimage import gaussian_filter
def skin(s,N,n,rng):
    m=s.to_mesh();V=np.asarray(m.vert_properties)[:,:3].astype(float);T=V[np.asarray(m.tri_verts)];c=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(c,axis=1);i=rng.choice(len(T),n,p=A/A.sum());a,b=rng.random((2,n));f=a+b>1;a[f],b[f]=1-a[f],1-b[f];p=T[i,0]+a[:,None]*(T[i,1]-T[i,0])+b[:,None]*(T[i,2]-T[i,0]);q=c[i]/np.maximum(A[i],1e-12)[:,None]
    k=np.abs(np.arctan2(p[:,1],p[:,2]))<=np.pi/N+1e-3;p,q=p[k],q[k];P=[];Q=[]
    for j in range(N):t=2*np.pi*j/N;c_,s_=np.cos(t),np.sin(t);M=np.array([[1,0,0],[0,c_,s_],[0,-s_,c_]]);P.append(p@M.T);Q.append(q@M.T)
    return np.concatenate(P),np.concatenate(Q)
def draw(p,W=900,hgt=900,scale=2.75,yaw=33,pitch=17,n=4500000):
    P=bodies(p);N=P['N'];rng=np.random.default_rng(0);b,bn=skin(P['body'],N,n*6//N,rng);h,hn=skin(P['hubs'][0],N,n//N,rng);X=np.concatenate([b,h]);Nn=np.concatenate([bn,hn]);C=np.concatenate([np.tile([.96,.50,.22],(len(b),1)),np.tile([.62,.68,.72],(len(h),1))]);X=X-[P['xe']/2,0,0]
    a,e=np.radians(yaw),np.radians(pitch);f=np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]);r=np.array([-np.sin(a),np.cos(a),0]);u=np.cross(f,r);L=f*.55+u*.65-r*.45;L/=np.linalg.norm(L)       # looking from behind and a bit above, light from the upper left
    S=2;w_,h_=W*S,hgt*S;x=(X@r)*scale*S+w_/2;y=h_/2-(X@u)*scale*S;z=X@f;k=(Nn@f)>0;x,y,z=x[k].astype(int),y[k].astype(int),z[k];sh=(.30+.75*np.clip(Nn[k]@L,0,1))[:,None]*C[k]+.25*np.clip(Nn[k]@((L+f)/np.linalg.norm(L+f)),0,1)[:,None]**30
    ok=(x>0)&(x<w_-1)&(y>0)&(y<h_-1);x,y,z,sh=x[ok],y[ok],z[ok],sh[ok];d=np.array([(i,j) for i in(-1,0,1) for j in(-1,0,1)]);x=np.concatenate([x+i for i,_ in d]);y=np.concatenate([y+j for _,j in d]);z=np.tile(z.astype(np.float32),9);sh=np.tile(sh.astype(np.float32),(9,1));o=np.argsort(z);I=np.tile(np.array([7,26,43])/255.,(h_,w_,1));I[y[o],x[o]]=sh[o];D=np.full((h_,w_),np.nan);D[y[o],x[o]]=z[o]
    B=np.where(np.isnan(D),-200,D);sd=np.clip((gaussian_filter(B,14)-B)/45,0,.55)[...,None];I=np.where(np.isnan(D)[...,None],I,I*(1-sd));I=np.clip(I,0,1);return (I.reshape(hgt,S,W,S,3).mean((1,3))*255).astype(np.uint8)
if __name__=="__main__":Image.fromarray(np.concatenate([draw(json.loads(a)) for a in sys.argv[2:]],1)).save(sys.argv[1])
