"""Create vector figures from the simulation trace and the validated CSV summaries."""
import math,sys,csv,json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'paper/figures'
FOLDER.mkdir(exist_ok=True)
INK='#102f30'; TEAL='#006750'; GREY='#4b6261'; WHITE='#ffffff'; SEA='#ddede6'
GRID='#c5d4ce'; FILL='#f0f4ef'; TAN='#f1e5d8'; RUST='#9e481c'; BLUE='#265276'
# Use the portable Bitstream Vera pair included with ReportLab. The figures
# embed font subsets, so rendering does not rely on system font substitution.
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import reportlab
fontroot=Path(reportlab.__file__).parent/'fonts'
font=mono='Vera'
bold=strong='VeraBold'
pdfmetrics.registerFont(TTFont(font,str(fontroot/'Vera.ttf')))
pdfmetrics.registerFont(TTFont(bold,str(fontroot/'VeraBd.ttf')))


class Fig:
    def __init__(self,title,slug,h):
        self.h=h
        self.c=canvas.Canvas(str(FOLDER/(slug+'.pdf')),pagesize=(520,h),invariant=1)
        self.c.setTitle(title)
        self.c.setCreator('Decision-First Computing')
        self.c.setAuthor('Hardware synthesis study')
        self.c.setLineCap(1)
        self.c.setLineJoin(1)

    def text(self,x,y,s,sz=10,f=font,color=INK,align='l',maxwidth=None):
        sz*=0.92
        w=stringWidth(str(s),f,sz)
        if maxwidth and w>maxwidth+.1:
            raise ValueError((s,w,maxwidth))
        x=x-{'l':0,'c':.5,'r':1}[align]*w
        assert -.5<=x and x+w<=520.5 and 0<y<self.h,(s,x,w,y)
        self.c.setFillColor(HexColor(color)); self.c.setFont(f,sz)
        self.c.drawString(x,self.h-y,str(s))

    def rect(self,x,y,w,h,c=FILL,r=3,line=None):
        self.c.setFillColor(HexColor(c))
        self.c.setStrokeColor(HexColor(line or c)); self.c.setLineWidth(.65)
        self.c.roundRect(x,self.h-y-h,w,h,r,stroke=int(bool(line)),fill=1)

    def line(self,pts,color=GREY,w=1,arrow=False,dash=False):
        self.c.setLineWidth(w); self.c.setStrokeColor(HexColor(color))
        if dash:self.c.setDash(3,3)
        p=self.c.beginPath()
        for i,(x,y) in enumerate(pts):
            (p.moveTo if i==0 else p.lineTo)(x,self.h-y)
        self.c.drawPath(p); self.c.setDash()
        if arrow:
            u,v=pts[-2]; dx,dy=x-u,y-v; norm=math.hypot(dx,dy)
            dx/=norm;dy/=norm
            p=self.c.beginPath();p.moveTo(x,self.h-y)
            p.lineTo(x-dx*6+dy*3,self.h-y+dy*6+dx*3)
            p.lineTo(x-dx*6-dy*3,self.h-y+dy*6-dx*3); p.close()
            self.c.setFillColor(HexColor(color));self.c.drawPath(p,stroke=0,fill=1)
    def box(self,x,y,w,title,bottom,emph=False):
        self.rect(x,y,w,44,TEAL if emph else FILL,5,None if emph else GRID)
        self.text(x+w/2,y+17,title,10.5,bold,WHITE if emph else INK,'c',w-8)
        self.text(x+w/2,y+33,bottom,9.5,font,WHITE if emph else GREY,'c',w-8)
    def save(self):
        self.c.showPage()
        self.c.save()


def trace():
    table=list(csv.DictReader((ROOT/'results/worked.csv').open()))
    f=Fig('A real RTL trace across three accepted planes','trace',189)
    f.text(4,14,'Plane',10,bold)
    for i in range(16):
        f.text(70+i*24,14,i,9,mono,GREY,'c')
    f.text(495,14,'Live',10,bold,INK,'c')
    f.line([(4,22),(516,22)],GRID,.8)
    for j,row in enumerate(table):
        y=29+28*j; live=0
        f.text(4,y+16,'0'+str(j+1),12,strong)
        for i in range(16):
            v=int(row[f'row_{i}'])
            dead=v==15
            if not dead:live+=1
            if dead and j and int(table[j-1][f'row_{i}'])==15:
                f.rect(59+i*24,y,22,23,FILL)
                continue
            f.rect(59+i*24,y,22,23,TAN if dead else TEAL if v<4 else SEA)
            f.text(70+i*24,y+15,'x' if dead else v,10.5,strong,
                   RUST if dead else WHITE if v<4 else INK,'c')
        f.text(495,y+16,live,12,strong,TEAL,'c')
    f.text(4,126,'Relative cost',9.5,bold)
    f.rect(81,117,10,10,TEAL,1)
    f.text(96,126,'Bottom bucket',9.5)
    f.rect(175,117,10,10,SEA,1)
    f.text(190,126,'Other survivor',9.5)
    f.rect(271,117,10,10,TAN,1)
    f.text(286,126,'Eliminated now',9.5)
    f.text(516,126,'Symbol 3 wins',10,bold,TEAL,'r')
    f.line([(4,138),(516,138)],GRID,.8)
    for j in range(12):
        x=4+43*j
        f.rect(x,148,39,15,TEAL if j<3 else FILL,2)
        if j<3:
            f.text(x+19.5,159,j+1,9,strong,WHITE,'c')
        else:
            for k in range(4):
                f.line([(x+3+k*8,160),(x+10+k*8,151)],GRID,.8)
    f.text(4,180,'96 bits read',10,bold,TEAL)
    f.text(133,180,'288 bits left unread',10,bold,GREY)
    f.text(516,180,'12 possible reads of 32 bits',9.5,font,GREY,'r')
    f.save()


def architecture():
    f=Fig('Clock boundary in the retimed winner circuit','architecture',246)
    f.box(2,12,110,'Signed plane','32 input bits')
    f.box(139,12,116,'Count mask hits','16 counts of 0 to 16')
    f.box(282,12,103,'Update','2g + count')
    f.box(410,12,108,'Raw registers','16 x 6 bits',True)
    for u,v in [(112,139),(255,282),(385,410)]:f.line([(u,34),(v,34)],INK,1.2,True)
    f.line([(464,56),(464,96)],TEAL,1.4,True)
    f.text(473,80,'z',11,strong,TEAL)
    f.box(394,96,124,'Lowest bucket','six possible bases')
    f.box(267,96,102,'Translate','discard at 13')
    f.line([(394,118),(369,118)],INK,1.2,True)
    f.line([(318,96),(318,56)],TEAL,1.3,True)
    f.text(328,80,'g',11,strong,TEAL)
    f.line([(428,76),(354,76),(354,96)],GREY,.9,True,True)
    f.line([(464,76),(428,76)],GREY,.9,False,True)
    f.box(139,96,104,'Resolve','low bits + priority')
    f.line([(267,118),(243,118)],TEAL,1.2,True)
    f.box(2,96,110,'Sign witness','16 match flags')
    f.line([(57,56),(57,96)],INK,1.2,True)
    f.box(139,180,146,'Retire or request','index and plane control')
    f.box(347,180,171,'Registered response','done and four-bit index',True)
    f.line([(191,140),(191,180)],INK,1.2,True)
    f.line([(57,140),(57,202),(139,202)],INK,1.2,True)
    f.line([(285,202),(347,202)],INK,1.2,True)
    f.text(4,239,'The dashed path supplies z to the subtraction. Only the raw values cross the feedback register.',9.25,font,GREY)
    f.save()


def streams():
    f=Fig('Two hardware contracts for a chip stream','streams',174)
    f.text(3,14,'A    Direct accumulation',11,bold)
    f.box(3,24,117,'32 chip clocks','one 12-bit input')
    f.box(149,24,135,'Update 16 sums','constant-mask select')
    f.box(312,24,126,'Pipelined minimum','two stages')
    f.text(516,44,'32',14,strong,TEAL,'r');f.text(516,58,'slots / query',9,font,GREY,'r')
    for x,to in [(120,149),(284,312)]:f.line([(x,46),(to,46)],INK,1.2,True)
    f.line([(3,81),(516,81)],GRID,.8)
    f.text(3,101,'B    Single-buffer conversion',11,bold)
    f.box(3,112,117,'32 chip clocks','one 12-bit input')
    f.box(149,112,135,'384-bit register file','transpose and select')
    f.box(312,112,126,'Retimed decision','P reads and retire',True)
    f.text(516,132,'33 + P',14,strong,TEAL,'r');f.text(516,146,'slots / query',9,font,GREY,'r')
    for x,to in [(120,149),(284,312)]:f.line([(x,134),(to,134)],INK,1.2,True)
    f.text(3,170,'Both receive every chip. Only a plane-resident source can avoid the original input reads.',9.25,font,GREY)
    f.save()


def data():
    path=ROOT/('work' if '--preview' in sys.argv else 'results')
    rows={(d['name'],d['group']):d for d in csv.DictReader((path/'performance.csv').open())}
    area={d['name']:d for d in csv.DictReader((path/'area_timing.csv').open())}
    return rows,area


def distributions(rows):
    f=Fig('How many words must be read?','reads',228)
    groups=['noise25','noise50','noise100','noise200','noise400','faded','uniform','collision','lsb']
    labels=['0.25','0.50','1.00','2.00','4.00','Faded','Random','Two signals','LSB only']
    for x,n,c in [(5,'Bucket, Q = 4',TEAL),(148,'Exact prefix bound',BLUE),(320,'Sign check only',RUST)]:
        f.rect(x,3,10,10,c,2);f.text(x+15,12,n,10,bold,c)
    y0=182; unit=11.8
    for t in (0,3,6,9,12):
        y=y0-unit*t
        f.line([(25,y),(517,y)],GRID,.75)
        f.text(17,y+3,t,9.5,mono,GREY,'r')
    for i,g in enumerate(groups):
        x=51+54.5*i
        for j,(m,c) in enumerate([('fast',TEAL),('rtpair',BLUE),('rtsign',RUST)]):
            v=float(rows[m,g]['mean_planes'])
            f.rect(x-16+11*j,y0-unit*v,9,unit*v,c,0)
        f.text(x,y0+15,labels[i],9.5,font,INK,'c')
    f.line([(27,205),(294,205)],GREY,.6)
    f.text(161,221,'Noise standard deviation / chip amplitude',9.5,bold,GREY,'c')
    f.line([(302,205),(517,205)],GREY,.6)
    f.text(410,221,'Stress cases',9.5,bold,GREY,'c')
    f.text(517,29,'Full evaluation always reads 12 words',9,font,GREY,'r')
    f.save()


def compare(rows,area):
    entries=[('fast','Retimed buckets'),('boundpair','Compact pair'),('rtmin','Exact normalization'),
             ('rtpair','Full-width pair'),('pipe','Pipelined scores'),('fixed','Full scores')]
    f=Fig('Frequency-scaled throughput and pin charging estimates','comparison',216)
    f.text(3,13,'Circuit',10,bold)
    f.text(116,13,'M decisions / s',10,bold)
    f.text(328,13,'Pin charging, pJ / decision',10,bold)
    for x,scale,values in [(116,13.6,(0,5,10)),(328,3.62,(0,20,40))]:
        for v in values:
            f.text(x+scale*v,31,v,9,mono,GREY,'c')
            f.line([(x+scale*v,38),(x+scale*v,185)],GRID,.7)
    for i,(name,label) in enumerate(entries):
        y=49+i*25
        d=rows[name,'noise100']
        f.text(3,y+3,label,10,bold if not i else font)
        v=float(d['est_Mquery_s'])
        f.rect(116,y-5,13.6*v,10,TEAL if not i else '#80aa9b',1)
        a=area[name]; lo=float(a['mhz_min'])/float(d['mean_slots']);hi=float(a['mhz_max'])/float(d['mean_slots'])
        x0=116+lo*13.6;x1=116+hi*13.6
        f.line([(x0,y),(x1,y)],INK,1)
        for x in (x0,x1):f.line([(x,y-3),(x,y+3)],INK,.85)
        f.text(299,y+3,f'{v:.2f}',10,mono,INK,'r')
        v=float(d['stdcell_pin_pJ'])
        f.rect(328,y-5,3.62*v,10,BLUE if not i else '#97afc2',1)
        f.text(518,y+3,f'{v:.2f}',10,mono,INK,'r')
    f.line([(3,192),(518,192)],GRID,.75)
    f.text(3,208,'Left uses FPGA timing across three seeds. Right uses a separate standard-cell mapping at 1.10 V.',9.3,font,GREY)
    f.save()



def grid():
    f=Fig('Why winner labels determine relative offsets','states',157)
    f.text(4,14,'Winning row',10.5,bold)
    f.text(169,14,'Unit steps reveal two exact ties',11,bold)
    colors=[TEAL,BLUE,RUST]
    for x in range(4):
        f.text(42+25*x,32,x,9,bold,GREY,'c')
    f.text(134,31,'u0',9,bold,GREY)
    f.text(4,149,'u1',9,bold,GREY)
    for y in range(4):
        f.text(14,54+25*y,y,9,bold,GREY,'c')
        for x in range(4):
            s=[x,y,2]
            i=s.index(min(s))
            f.rect(31+x*25,39+y*25,22,22,colors[i],2)
            f.text(42+x*25,54+y*25,i,11,bold,WHITE,'c')
    for x,y,dx,dy in [(1,1,1,0),(3,2,0,1)]:
        f.rect(29+x*25,37+y*25,26+25*dx,26+25*dy,WHITE,2)
        for j in [0,1]:
            tx=x+dx*j;ty=y+dy*j
            s=[tx,ty,2]
            i=s.index(min(s))
            f.rect(31+tx*25,39+ty*25,22,22,colors[i],2)
            f.text(42+tx*25,54+ty*25,i,11,bold,WHITE,'c')
        f.c.setLineWidth(1.5);f.c.setStrokeColor(HexColor(INK))
        f.c.roundRect(29+x*25,f.h-37-y*25-26-25*dy,26+25*dx,26+25*dy,2,stroke=1,fill=0)
    f.text(169,36,'Suffixes',9.5,bold,GREY)
    f.text(322,36,'Winner',9.5,bold,GREY)
    f.text(414,36,'Cost difference',9.5,bold,GREY)
    for i,row in enumerate([('(1, 1, 2)  to  (2, 1, 2)','0 to 1','C0 − C1   0 to 1'),
                            ('(3, 2, 2)  to  (3, 3, 2)','1 to 2','C1 − C2   0 to 1')]):
        y=60+i*27
        f.line([(169,y-16),(518,y-16)],GRID,.75)
        for x,s in zip([169,322,414],row): f.text(x,y,s,10.5)
    f.line([(169,98),(518,98)],GRID,.75)
    f.text(169,117,'Only the horizontal and vertical neighbors are needed.',10,font,GREY)
    f.text(169,134,'All three labels are connected through these two changes.',10,font,GREY)
    f.save()


def memory():
    f=Fig('Physical reads around a three-plane decision','memory',159)
    # Entries at slot 0 denote the first read request after loading.
    f.text(4,14,'Clock slot',10,bold)
    for col in range(7):
        f.text(143+57*col,14,col,10,bold,GREY,'c')
    rows=[('Read ahead',['A0','A1','A2','A3','B0','B1','B2']),
          ('At the core',['','A0','A1','A2','Done A','B0','B1']),
          ('On demand',['A0','','A1','','A2','','B0']),
          ('At the core',['','A0','','A1','','A2','Done A'])]
    for i,(label,cells) in enumerate(rows):
        y=24+i*24+(9 if i>1 else 0)
        f.text(4,y+14,label,10,bold if i%2==0 else font,INK if i%2==0 else GREY)
        for col,s in enumerate(cells):
            color=TAN if s=='A3' else TEAL if s=='Done A' else SEA if s and s.startswith('A') else FILL
            f.rect(116+57*col,y,54,20,color,2)
            if s:
                f.text(143+57*col,y+14,s,10,bold,WHITE if color==TEAL else RUST if color==TAN else INK,'c')
    f.line([(4,74),(514,74)],GRID,.8)
    f.text(4,148,'A and B are consecutive pages. A3 is read from RAM but discarded when A retires.',9.5,font,GREY)
    f.save()

def compact():
    f=Fig('Shared stopping predicates on bounded gaps','compact',113)
    f.box(2,6,97,'Normalize','min gap = 0')
    f.box(136,6,104,'104 tests','gap vs. threshold')
    f.box(277,6,110,'16 hypotheses','all rivals pass')
    f.box(424,6,94,'Any true?','retire early',True)
    for x,y in [(99,136),(240,277),(387,424)]:f.line([(x,28),(y,28)],INK,1.2,True)
    f.line([(115,28),(115,87),(185,87)],TEAL,1.2,True)
    f.box(185,65,151,'First zero','lowest-index priority')
    f.line([(336,87),(471,87)],TEAL,1.2,True)
    f.text(399,81,'Winner index',9.5,bold,TEAL,'c')
    f.text(2,82,'16 gaps',10,bold,TEAL)
    f.text(2,97,'4 bits per lane',9.5,font,GREY)
    f.save()



def supplier():
    rows={r['name']:r for r in csv.DictReader((ROOT/'results/resident.csv').open())}
    sim={r['name']:r for r in csv.DictReader((ROOT/'results/supply.csv').open())
         if float(r['supplier_Mwords_s'])==30}
    threshold=json.loads((ROOT/'results/supply.json').read_text())['threshold_Mwords_s']
    f=Fig('Loading cost at a shared supplier rate','supplier',228)
    f.text(4,13,'M decisions / s',10,bold,GREY)
    for x,name,color in [(144,'Bucket',TEAL),(244,'Pipeline',RUST)]:
        f.line([(x,10),(x+20,10)],color,2.2)
        f.text(x+26,13,name,10,bold,color)
    f.text(516,13,'Fresh 16-query batches',9.5,font,GREY,'r')
    def px(u): return 27+5.42*u
    def py(v): return 181-46*v
    for v in (0,1,2,3):
        y=py(v)
        f.text(16,y+3,v,10,mono,GREY,'r')
        f.line([(px(0),y),(px(90),y)],GRID,.8)
    for u in (0,15,30,45,60,75,90):
        x=px(u)
        f.text(x,198,u,9.5,mono,GREY,'c')
    for u,caption in [(30,'Test at 30'),(threshold,f'Tie near {threshold:.2f}')]:
        x=px(u)
        f.line([(x,42),(x,py(0))],GREY,.75,dash=True)
        f.text(x,35,caption,9,bold,GREY,'c')
    for name,color in [('pipe',RUST),('fast',TEAL)]:
        freq=float(rows[name]['mhz_median'])
        residual=(float(rows[name]['loaded_slots'])-12)/freq
        def calc(rate): return 1/(12/min(rate,freq)+residual) if rate>0 else 0
        points=[(px(r/10),py(calc(r/10))) for r in range(901)]
        f.line(points,color,2)
        y=py(float(sim[name]['integer_slots_Mquery_s']))
        f.c.setFillColor(HexColor(color))
        f.c.circle(px(30),f.h-y,3.1,stroke=0,fill=1)
        f.text(512,py(calc(90))-6,f'{calc(90):.2f}',9,bold,color,'r')
    f.text(268,219,'Supplier cap during loading, millions of 32-bit words per second',10,font,GREY,'c')
    f.save()

if __name__=='__main__':
    trace(); architecture(); streams(); grid(); memory(); compact(); supplier()
    tbl,area=data()
    distributions(tbl);compare(tbl,area)
