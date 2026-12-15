def brentq(f,a,b):
    for _ in range(100):
        m=(a+b)/2
        if f(a)*f(m)<=0: b=m
        else: a=m
    return (a+b)/2
def q12(Vr,Rs,beta=120,Vd=0.75):
    # Vc = Vr - Rs*Ic - Vd ; Ic = beta*(Vc-0.7)/33k
    Vc = (Vr-Vd + Rs*beta*0.7/33e3)/(1+Rs*beta/33e3); Ic=beta*(Vc-0.7)/33e3
    return max(Ic,0),Vc
def ib(V): return max((V-0.7)/10e3-0.7/10e3,0)
for VC3 in (7.4,8.4,6.8):
  for beta in (80,120,180):
    def uhf(Vr):
        Iq,Vc=q12(Vr,10,beta); I34=max((Vr-0.9)/330,0); I8=max((Vr-0.9)/330,0); I10=max((Vr-1.8)/150,0)
        It=Iq+I34+I8+I10+3*ib(Vr)
        return VC3-0.15-56*It-Vr, (Iq,Vc,I34,I8,I10,It)
    Vr=brentq(lambda v:uhf(v)[0],0.5,VC3); r=uhf(Vr)[1]
    def vhf(Vr):
        Iq,Vc=q12(Vr,220,beta); I17=max((Vr-2.55)/100,0); It=Iq+I17
        return VC3-0.15-56*It-Vr,(Iq,Vc,I17,It)
    Vv=brentq(lambda v:vhf(v)[0],0.5,VC3); s=vhf(Vv)[1]
    print(f"VC3={VC3} b={beta} UHF rail={Vr:.2f}V Q12 Ic={r[0]*1e3:.1f}mA Vc={r[1]:.2f} D3/4={r[2]*1e3:.1f} D17/18={r[3]*1e3:.1f} D23/20={r[4]*1e3:.1f} tot={r[5]*1e3:.0f}mA | VHF rail={Vv:.2f} Q12 Ic={s[0]*1e3:.1f} Vc={s[1]:.2f} D25-24-21={s[2]*1e3:.1f} tot={s[3]*1e3:.0f}")
