import sys;exec(open(sys.argv[1]+'/meas.py').read())
print('MJ L',MJ.L)
print('U8 west wall v=0');
for n,x,y in [('pier L top',983,285),('pier L cx/parapet top',985,325),('pier R axis parapet',1190,320),('sign base mould',1085,385),('flag L top',983,160),('flag R top',1189,160),('ground at R',1190,520),('win top',1118,422),('win bot',1118,475),('win L',1096,422),('win R',1137,422)]: print(n,onplane('U8',b8(x,y),MJ,v=0))
print('J109 west');
for n,x,y in [('pier L right edge',333,318),('pier Ledge',232,318),('farleft top',155,315),('parapet top at pier',335,425),('parapet top right',1088,415),('sign M top',445,450),('sign C',910,445),('sign mid base',690,565),('mould',800,600),('win1 L top',400,768),('win1 bot',400,965),('win2 L',520,770),('win3 L bot',712,978),('win3 R',815,978),('sill',900,1000)]: print(n,onplane('J109',j9(x,y),MJ,v=0))
print('SS58 west')
for n,x,y in [('pierL parapet',648,640),('gable L',255,440),('gable top',330,435),('gable R end',550,575),('swag bottom',500,775),('win R L top',680,880),('win R bot',680,1045),('win R R',780,1045),('next win',803,1045),('wall base',650,1125),('wall left end',567,1120)]: print(n,onplane('SS58',s5r(x,y),MJ,v=0))
print('U8 south front u=0 (depth, z)')
for n,x,y in [('gable L foot',1200,300),('gable peak',1268,243),('hidden R',1298,262),('win',1270,290),('mould',1240,378),('arch1 c',1219,440),('arch1 top',1219,422),('arch2 c',1267,440),('arch2 top',1267,420),('pier between',1243,440),('floor',1240,495)]: print(n,onplane('U8',b8(x,y),MJ,u=0,g=(15,95)))
