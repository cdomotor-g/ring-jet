import openpyxl,re
f="../xl/ring-jet-parts-list.xlsx";V=openpyxl.load_workbook(f,data_only=True);W=openpyxl.load_workbook(f)
fx=V["Summary"]["B12"].value;P=V["Parts"];n=P.max_row;G={};bad=0;cnt=0
def ck(ws,a,e):
    global bad,cnt;cnt+=1;v=V[ws][a].value
    if v is None or abs(v-e)>1e-6:bad+=1;print("BAD",ws,a,v,e)
for i in range(2,n+1):
    q,p,c=(P.cell(i,k).value for k in(3,4,5));e=p/fx if c=="USD" else p;ck("Parts",f"F{i}",e);G[i]=q*e;ck("Parts",f"G{i}",G[i])
st={};es={}
for i in G:
    s=P.cell(i,1).value;st[s]=st.get(s,0)+G[i];es[s]=es.get(s,0)+(G[i] if P.cell(i,8).value=="Estimate" else 0)
for r in(5,6,7):k=V["Summary"].cell(r,1).value;ck("Summary",f"B{r}",st[k]);ck("Summary",f"C{r}",es[k])
ck("Summary","B8",sum(st.values()));ck("Summary","C8",sum(es.values()))
O=V["Ready-made option"];t=0
for r in(4,5,12):
    d=O.cell(r,3).value/fx;ck(O.title,f"D{r}",d);ck(O.title,f"E{r}",d*O.cell(r,2).value);t+=d*O.cell(r,2).value if r<12 else 0
name={i:P.cell(i,2).value for i in G}
x=st["2 One motor"]-sum(G[i] for i in G if P.cell(i,1).value.startswith("2") and ("motor" in name[i] or "ESC" in name[i]));ck(O.title,"E6",x)
y=sum(G[i] for i in G if P.cell(i,1).value.startswith("3") and any(k in name[i] for k in("fuse holder","master switch","Kill","Sealed","Tinned")));ck(O.title,"E7",y)
z=sum(G[i] for i in G if P.cell(i,1).value.startswith("3") and any(k in name[i] for k in("DN150","DN225","PETG","inserts","Stainless")));ck(O.title,"E8",z)
ck(O.title,"E10",t+x+y+z);ck("Summary","B9",t+x+y+z)
nf=sum(c.data_type=="f" for w in W for r in w for c in r);print("formulas",nf,"checked",cnt,"bad",bad,{k:round(v) for k,v in st.items()},"total",round(sum(st.values())),"ready",round(t+x+y+z))
