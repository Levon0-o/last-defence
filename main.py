import math, random, sys
import pygame

pygame.init()
W, H = 960, 680
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("LAST-DEFENSE // CAR CHAOS")
clock = pygame.time.Clock()
F = pygame.font.SysFont("consolas", 20, bold=True)
S = pygame.font.SysFont("consolas", 14, bold=True)
XL = pygame.font.SysFont("consolas", 58, bold=True)
CYAN=(48,225,255); WHITE=(238,244,250); RED=(255,70,85); GOLD=(255,195,65)
ROAD_L, ROAD_R = 245, 715
LANES = [303, 421, 539, 657]
traffic_colors=[(230,65,75),(235,170,45),(115,105,230),(60,185,130),(205,215,225)]

def label(txt,font,color,pos,center=False):
    im=font.render(str(txt),True,color); r=im.get_rect()
    if center:r.center=pos
    else:r.topleft=pos
    screen.blit(im,r)

def car(color, player=False):
    s=pygame.Surface((58,104),pygame.SRCALPHA)
    # drop shadow, tyres, body
    pygame.draw.ellipse(s,(0,0,0,100),(3,8,52,94))
    for x in (2,47):
        pygame.draw.rect(s,(8,10,14),(x,24,9,24),border_radius=3)
        pygame.draw.rect(s,(8,10,14),(x,65,9,24),border_radius=3)
    pygame.draw.polygon(s,tuple(max(0,c-48) for c in color),[(12,5),(46,5),(54,25),(54,82),(45,99),(13,99),(4,82),(4,25)])
    pygame.draw.polygon(s,color,[(15,4),(43,4),(51,24),(49,83),(42,97),(16,97),(9,83),(7,24)])
    pygame.draw.polygon(s,tuple(min(255,c+35) for c in color),[(15,7),(43,7),(47,22),(11,22)])
    pygame.draw.polygon(s,(17,35,48),[(14,27),(44,27),(42,48),(16,48)])
    pygame.draw.polygon(s,(25,48,62),[(16,55),(42,55),(40,72),(18,72)])
    pygame.draw.line(s,(115,160,180),(17,29),(40,29),2)
    pygame.draw.rect(s,(255,245,190),(11,10,9,4),border_radius=2)
    pygame.draw.rect(s,(255,245,190),(38,10,9,4),border_radius=2)
    pygame.draw.rect(s,(255,45,55),(11,88,9,5),border_radius=2)
    pygame.draw.rect(s,(255,45,55),(38,88,9,5),border_radius=2)
    if player:
        pygame.draw.line(s,CYAN,(7,50),(7,78),3); pygame.draw.line(s,CYAN,(51,50),(51,78),3)
        pygame.draw.polygon(s,(255,255,255),( (29,3),(34,14),(29,12),(24,14)))
    return s

PLAYER=car((28,145,220),True)
cars=[car(c) for c in traffic_colors]

def reset():
    return dict(x=480., traffic=[], particles=[], spawn=.5, road=0., score=0., speed=220., nitro=100., boost=False, over=False, near=0., flash=0.)
g=reset(); best=0

def spawn():
    lane=random.choice(LANES)
    return dict(x=lane+random.randint(-8,8),y=-130.,speed=random.randint(20,115),img=random.choice(cars),passed=False)

def background(offset):
    screen.fill((7,12,20))
    # distant skyline
    for i in range(18):
        x=i*58-15; h=100+(i*47%115)
        pygame.draw.rect(screen,(13,23,34),(x,175-h,42,h+190))
        for yy in range(190-h,170,22):
            for xx in (x+9,x+25):
                pygame.draw.rect(screen,(26,61,75),(xx,yy,7,9))
    # roadside grass and shoulders
    pygame.draw.rect(screen,(17,43,39),(0,0,ROAD_L,H)); pygame.draw.rect(screen,(17,43,39),(ROAD_R,0,W-ROAD_R,H))
    for side in (0,1):
        for y in range(-40+int(offset%130),H,130):
            x=ROAD_L-55 if side==0 else ROAD_R+55
            pygame.draw.circle(screen,(22,72,61),(x,y),17)
            pygame.draw.circle(screen,(31,103,75),(x-7,y-8),10)
    # asphalt and textured shoulders
    pygame.draw.rect(screen,(26,31,40),(ROAD_L,0,ROAD_R-ROAD_L,H))
    pygame.draw.rect(screen,(185,52,60),(ROAD_L,0,8,H)); pygame.draw.rect(screen,(185,52,60),(ROAD_R-8,0,8,H))
    pygame.draw.rect(screen,(74,79,86),(ROAD_L+8,0,5,H)); pygame.draw.rect(screen,(74,79,86),(ROAD_R-13,0,5,H))
    for lane in (362,480,598):
        y=-100+int(offset%104)
        while y<H:
            pygame.draw.rect(screen,(190,196,195),(lane-2,y,4,52),border_radius=2); y+=104
    # roadside lamps and light pools
    for y in range(-30+int(offset%145),H,145):
        for x in (ROAD_L-20,ROAD_R+20):
            pygame.draw.circle(screen,(45,160,180),(x,y),8)
            pygame.draw.circle(screen,CYAN,(x,y),3)

def hud():
    pygame.draw.rect(screen,(8,15,24),(18,18,235,91),border_radius=12)
    label("DISTANCE",S,(130,155,170),(34,28))
    label(f"{int(g['score']):07d} m",F,WHITE,(34,49))
    label(f"RECORD  {best:07d}",S,CYAN,(34,81))
    pygame.draw.rect(screen,(8,15,24),(W-248,18,230,91),border_radius=12)
    label("NITRO / SPACE",S,(130,155,170),(W-230,28))
    pygame.draw.rect(screen,(42,55,66),(W-230,54,194,13),border_radius=6)
    pygame.draw.rect(screen,CYAN,(W-230,54,int(194*g['nitro']/100),13),border_radius=6)
    label(f"{int(g['speed']*(1.55 if g['boost'] else 1)*.52)} KM/H",F,GOLD,(W-230,77))

def draw():
    background(g['road'])
    # traffic and player shadows are built into sprites
    for t in g['traffic']:
        screen.blit(t['img'],t['img'].get_rect(center=(int(t['x']),int(t['y']))))
    if g['boost'] and not g['over']:
        for _ in range(2):
            pygame.draw.polygon(screen,(255,random.randint(130,220),55),[(g['x']-8,H-100),(g['x'],H-48-random.randint(0,20)),(g['x']+8,H-100)])
    screen.blit(PLAYER,PLAYER.get_rect(center=(int(g['x']),H-130)))
    for p in g['particles']:
        pygame.draw.circle(screen,p[3],(int(p[0]),int(p[1])),max(1,int(p[2])))
    hud()
    if g['near']>0: label("NEAR MISS  +250",F,GOLD,(W//2,H-38),True)
    # subtle scanline vignette
    for y in range(0,H,4): pygame.draw.line(screen,(0,0,0),(0,y),(W,y),1)
    if g['over']:
        shade=pygame.Surface((W,H),pygame.SRCALPHA); shade.fill((2,5,10,215)); screen.blit(shade,(0,0))
        label("WRECKED",XL,RED,(W//2,H//2-80),True)
        label(f"DISTANCE  {int(g['score'])} m",F,WHITE,(W//2,H//2-12),True)
        label(f"PERSONAL BEST  {best} m",S,CYAN,(W//2,H//2+28),True)
        label("R  RESTART       ESC  EXIT",S,(165,180,190),(W//2,H//2+86),True)
    pygame.display.flip()

running=True
while running:
    dt=min(clock.tick(60)/1000,0.04)
    for e in pygame.event.get():
        if e.type==pygame.QUIT: running=False
        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_ESCAPE: running=False
            if g['over'] and e.key==pygame.K_r: g=reset()
    keys=pygame.key.get_pressed()
    if not g['over']:
        g['boost']=bool((keys[pygame.K_SPACE] or keys[pygame.K_LSHIFT]) and g['nitro']>0)
        g['nitro']=max(0,g['nitro']-(48 if g['boost'] else -15)*dt)
        steer=int(keys[pygame.K_RIGHT] or keys[pygame.K_d])-int(keys[pygame.K_LEFT] or keys[pygame.K_a])
        g['x']=max(ROAD_L+43,min(ROAD_R-43,g['x']+steer*(430 if g['boost'] else 370)*dt))
        g['speed']=min(560,g['speed']+8*dt)
        world=g['speed']*(1.55 if g['boost'] else 1)
        g['road']+=world*dt; g['score']+=world*dt*.09
        g['spawn']-=dt
        if g['spawn']<=0:
            g['traffic'].append(spawn()); g['spawn']=max(.38,.95-g['score']/24000)*random.uniform(.72,1.15)
        player=pygame.Rect(0,0,34,72); player.center=(int(g['x']),H-130)
        survivors=[]; g['near']=max(0,g['near']-dt)
        for t in g['traffic']:
            t['y']+=(world-t['speed'])*dt
            box=pygame.Rect(0,0,38,78); box.center=(int(t['x']),int(t['y']))
            if player.colliderect(box):
                g['over']=True; best=max(best,int(g['score']))
                for _ in range(28):
                    g['particles'].append([g['x'],H-130,random.randint(2,7),random.choice([RED,GOLD,(255,255,220)]),random.uniform(-180,180),random.uniform(-210,80)])
            elif not t['passed'] and t['y']>H-190:
                t['passed']=True
                if abs(t['x']-g['x'])<67:
                    g['score']+=250; g['near']=.8
            if t['y']<H+130: survivors.append(t)
        g['traffic']=survivors
        best=max(best,int(g['score']))
    for p in g['particles'][:]:
        p[0]+=p[4]*dt; p[1]+=p[5]*dt; p[2]-=5*dt
        if p[2]<=0:g['particles'].remove(p)
    draw()
pygame.quit(); sys.exit()
