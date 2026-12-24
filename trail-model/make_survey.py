"""Trail photo survey: crops the printed-page views into refs/, writes RESEARCH.md and survey/index.html."""
import json,html,os
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
H=Path(__file__).parent; R=H.parent; IM=H/'survey/img'
F=json.loads((H/'photo_files.json').read_text('utf-8'))
def find(k): 
    c=[i for i in F if k in i]; assert len(c)==1,(k,c); return R/F[c[0]]
def put(name,src,box=None,w=760):
    a=Image.open(src).convert('RGB'); X,Y=a.size
    if box: a=a.crop((int(box[0]*X),int(box[1]*Y),int(box[2]*X),int(box[3]*Y)))
    a.thumbnail((w,w)); a.save(IM/(name+'.jpg'),quality=82); return name+'.jpg'
B=[ # id, name, grade, note, [(key, box)]
('East side, from the bridge',None,None,None,None),
('55','Bismarck Cafe and beer garden','A','Two bell cupolas, awnings and veranda close up; the back, garden and piles in AP/7592.',['b228-00111','2269:0,.55,.62,1','awc2857']),
('56','Gay Paree Theatre','B','Small printed view of the front, plus its domes at the edge of the Jabour photos. Back in AP/7592.',['reid03','ss73']),
('57','Cafe de la Paix','A','Front with staff, and in line beside Jabour\'s.',['b225-00645','awc2882']),
('58','Jabour\'s Trained Wild Animal Arena','A','Straight on, and at an angle that gives the depth.',['b228-00116','reid18']),
('59','California Radium','B','Only the edge of the front, right of Jabour\'s.',['reid18']),
('60','Streets of Cairo','A','The pylon gate, the theatre and the inner street. The seaward booth wings are seen from the hill only.',['awc2898','jwpic-000153','2022653981']),
('61','The Cascades and Wild White Swan','A','Whole front, both side doors, lettering.',['awc2886']),
('62','Darkness and Dawn','B','Printed view, and its spires in the street photo.',['reid06']),
('63','Princess Trixie and the Diving Elk','A','The canvas mountain, straight on.',['z01513','b216-00476:.5,.25,.85,.8']),
('64','Trip to Niagara Falls','B','No straight view, but the painted boulder wall and rope bridge are large and sharp in the street photo. Placed here by its position next to the elk.',['b216-00476:.72,.1,1,.8','bb000390:.6,0,1,.8']),
('OP','Old Plantation','C','No photograph. Reid\'s picture with this name is really the Galveston Flood. The Sanborn marks it "to be built".',[]),
('TV','Televue, Shooting Gallery, Glimpse of the Harem','C','No photograph found. Plan and storeys from the Sanborn.',[]),
('54','Shooting the Chutes','A','Side view with the incline, plus the tower from the hill. Sanborn: floor 64 ft above the water.',['002-309','2022653997:.08,.42,.49,.88']),
('BG','Blue Grotto and Tozier\'s Indian Collection','B','Grotto front in print and from behind; Tozier\'s only as a roof.',['reid11','2022653997:.08,.62,.3,.82']),
('West side, from the bridge',None,None,None,None),
('72','Deutsches Haus (Kruse\'s)','B','No close front. Back and side are clear from the hill; the street veranda shows at an angle.',['jwpic-000171:.73,.72,.81,.8','awc2888:.68,.35,.95,.7']),
('73','Haunted Swing','B','Printed view of the front; tiered turrets also beside Siberia.',['reid15','ss87']),
('74','A Trip to Siberia','A','Onion domes, arch, lettering. The long gabled hall behind is clear from the hill.',['ss87','awc2304']),
('75','Fair Japan','A','Bazaar, torii gate and restaurant. The theatre and tea garden are seen from behind.',['awc2888','b225-00644']),
('78','Haunted Castle and Trip to Venus','A','Round tower and ruin; the back from the hill.',['002-312']),
('79','Infant Incubators','A','Straight on, twice.',['awc2853','osu-set049']),
('113','Mirror Maze','C','No photograph identified. It should be just left of the incubators.',[]),
('67','Hot Roast Beef stand','done','Already modeled.',['b216-00653']),
('68','Land of the Midnight Sun','A','Straight on.',['ss81']),
('69','Temple of Mirth','A','The clown face, straight on.',['002-311']),
('70','The Galveston Flood','A','Baroque front straight on, and large in the street photo.',['ss89','b216-00476:.15,.12,.4,.8']),
('71','Alaska-Klondike Placer Mine','A','Corner view of front and side; the far side and roof from above.',['ss90','2022654047:.27,.45,.46,.6']),
('66','Carnival of Venice','A','The stage city on its lagoon from several sides. Its seating and back are seen from the hill.',['awc2303','awc2302','awc2880','2022654047:.08,.4,.32,.6']),
]
P=R/'sources/archive-org'
def load():
    import pymupdf
    t={'03':(836,195,1150,452),'06':(288,455,587,760),'11':(288,763,532,1002),'15':(1440,763,1685,1002),'18':(1006,1008,1345,1245)}
    a=pymupdf.open(P/'lewis-clark-illustrated-reid/lewisclarkcente00reid.pdf')[29].get_pixmap(dpi=300).pil_image()
    k=a.width/2000
    for n,b in t.items(): a.crop([int(v*k) for v in b]).save(H/f'refs/reid{n}.jpg',quality=93)
    d=pymupdf.open(P/'sights-and-scenes/sightsscenesatle00lewi.pdf')
    for n in (73,81,87,89,90):
        a=d[n].get_pixmap(dpi=300).pil_image()
        if n==89: a=a.rotate(-90,expand=True)
        a.save(H/f'refs/ss{n}.jpg',quality=93)
if __name__=='__main__':
    load(); cards=[]; md=[]; G={'A':'Close photo','B':'Partial view','C':'Plan only','done':'Built'}; cnt={}; j=0
    for id,name,g,note,ph in B:
        if name is None: cards.append(f'<h2>{id}</h2>'); md.append(f'\n## {id}\n'); continue
        cnt[g]=cnt.get(g,0)+1; imgs=''
        for p in ph:
            k,_,b=p.partition(':'); src=H/f'refs/{k}.jpg' if k[:2] in('re','ss') else find(k); j+=1
            box=[float(v) for v in b.split(',')] if b else ((0,0,.5,1) if '20226' in k else None)
            imgs+=f'<a href="img/{(n:=put(f"p{j:02d}",src,box,1100))}"><img loading="lazy" src="img/{n}" alt="{html.escape(name)}, view {ph.index(p)+1}"></a>'
        num=id if id.isdigit() else ''
        cards.append(f'<article><header><span class="n">{num}</span><h3>{html.escape(name)}</h3><span class="g {g}">{G[g]}</span></header><p>{html.escape(note)}</p>'+(f'<div class="s">{imgs}</div>' if imgs else '')+'</article>')
        md.append(f'- **{num} {name}** ({G[g]}): {note} Photos: {", ".join(ph) or "none"}')
    put('plan',H/'refs/sanborn_trail.jpg',None,1500)
    put('deck',find('z01534'),(0,0,.95,1),1100); put('rear_w',find('jwpic-000171'),(.6,.65,1,.95),1100); put('rear_e',find('2269'),(0,.45,.62,1),1100); put('street',find('b216-00476'),(.08,.05,.98,.98),1100)
    t=(H/'survey_template.html').read_text('utf-8').replace('{{CARDS}}','\n'.join(cards))
    for k in G: t=t.replace('{{%s}}'%k,str(cnt.get(k,0)))
    (H/'survey/index.html').write_text(t,'utf-8'); (H/'coverage.md').write_text('# Trail photo coverage\n'+'\n'.join(md)+'\n','utf-8'); print(cnt,j,sum(f.stat().st_size for f in IM.glob('*'))/1e6)
