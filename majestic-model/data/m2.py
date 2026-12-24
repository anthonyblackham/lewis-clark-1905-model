import sys;exec(open(sys.argv[1]+'/meas.py').read())
def tri(obs,n):
    r=least_squares(lambda q:np.concatenate([(px(i,*MJ.w(q[0],q[1]),q[2])-uv)*[1,wy] for i,uv,wy in obs]),(35,20,108));print(n,r.x.round(1),[ (px(i,*MJ.w(r.x[0],r.x[1]),r.x[2])-uv).round(1).tolist() for i,uv,_ in obs])
tri([('U8',b8(1015,245),1),('J109',j9(395,236),1),('SS58',s5r(870,495),1)],'arc apex')
tri([('U8',b8(1125,262),1),('J109',j9(708,205),1)],'chimney top')
tri([('U8',b8(1125,320),1),('J109',j9(708,400),1)],'chimney base')
print('U8 finial',[ (n,px('U8',*MJ.w(35,t),110)) for n,t in(('t0',0),('t20',20),('t39',39))])
for t in(0,6,12,20,30,39):
    print('t',t,'arc L/R/apex U8',*[onplane('U8',b8(*p),MJ,v=t,g=(35,105))[0] for p in((960,268),(1015,245),(1115,310))],'J109',*[onplane('J109',j9(*p),MJ,v=t,g=(35,105))[0] for p in((165,295),(395,236),(680,405))],'SS58',*[onplane('SS58',s5r(*p),MJ,v=t,g=(35,105))[0] for p in((680,580),(870,495),(1045,550))])
