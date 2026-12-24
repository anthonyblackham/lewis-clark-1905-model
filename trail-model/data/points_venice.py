"""Stage 5: Carnival of Venice. Sanborn: quay front v 254.4, canal arm u 83.5-96.5, pit u 153-188.6 v 247.4-254.4. The campanile's place
(220, 310), the palace's SW corner (150, 303) and their heights come from crossing `hill` and `far` (review/_tri.py)."""
GROUPS={'venice':dict(dims={'Q':(25,2.5),'W':(20,2),'PS':(146,6),'P2':(150,1.5),'PN':(101,4),'PV':(280,8),'PW':(303,2),'PT':(61,2),'PD':(47,6),'PB':(36,5),'LU':(170,30),'LV':(268,12),'LT':(50,10),'TU':(205,30),'TV':(268,12),'TT':(50,10),'U1':(210,20),'LL':(24,2)},photos={
 'venice':dict(sc=.05,sig=4,start=((205,38,195),(165,38,280),1.0),pos=((205,30),(38,8),(195,14)),pts=[
  ('S top','PS','PT','PV',1113,280),('N top','PN','PT','PV',1587,327),('W top','P2','PT','PW',911,323),('S band','PS','PD','PV',1113,503),('N band','PN','PD','PV',1590,515),('S ledge','PS','PB','PV',1113,667),('N ledge','PN','PB','PV',1590,656),('W ledge','P2','PB','PW',912,672),
  ('pit S',188.6,'Q',254.4,750,961),('pit N low',153,'W',247.4,1503,945),('pit N top',153,'LL',247.4,1503,885),('quay','U1','Q',254.4,430,1001),('water','U1','W',254.4,430,1094),
  ('lion cap','LU','LT','LV',1030,483),('theo cap','TU','TT','TV',437,455),('camp',213.8,70,304.2,175,None),('camp lo',213.4,50,303.8,188,None)]),
 'ven2':dict(sc=.05,sig=4,start=((250,38,190),(170,36,280),1.0),pos=((245,35),(38,8),(195,16)),pts=[
  ('S top','PS','PT','PV',762,295),('N top','PN','PT','PV',1013,372),('W top','P2','PT','PW',555,305),('S band','PS','PD','PV',762,480),('N band','PN','PD','PV',1013,503),('S ledge','PS','PB','PV',762,607),('N ledge','PN','PB','PV',1013,628),('W ledge','P2','PB','PW',555,610),
  ('lion cap','LU','LT','LV',700,455),('theo cap','TU','TT','TV',330,380),('chan',97,24,256,1163,None)]),
 'gond':dict(sc=.05,sig=4,start=((120,27,205),(125,33,280),1.0),pos=((125,25),(28,5),(205,15)),pts=[
  ('S band','PS','PD','PV',258,248),('N band','PN','PD','PV',1215,138),('S ledge','PS','PB','PV',258,465),('N ledge','PN','PB','PV',1215,427),('S foot','PS','Q','PV',258,684),
  ('chan top',97,'Q',256,735,796),('chan low',97,'W',256,735,908),('bridge S',95.8,'Q',274,1035,745),('lion cap','LU','LT','LV',228,243),('lion foot','LU','Q','LV',228,672),('camp',214,60,315.8,75,None)])})}
