import pygame, random, sys, math, os

# --- Init ---
pygame.init()
WIDTH, HEIGHT, CELL_SIZE = 600, 600, 20
CELL_NUMBER = WIDTH // CELL_SIZE
FPS = 10

# --- Colors ---
BLACK = (10, 10, 10)
GREEN_BODY = (0, 180, 0)
GREEN_HEAD = (0, 220, 0)
RED = (255, 60, 60)
WHITE = (240, 240, 240)
GRAY = (50, 50, 50)
YELLOW = (255, 215, 0)  # طلایی برای مدال
PURPLE = (160, 60, 255)
BLUE = (60, 180, 255)
BROWN = (139,69,19)

# --- Display ---
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🐍 Snake")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 40)
big_font = pygame.font.Font(None, 70)

# --- Helper: load icon with fallback ---
def load_icon_with_fallback(filename, size=(60,60), kind="generic"):
    surf = pygame.Surface(size, pygame.SRCALPHA)
    w, h = size
    cx, cy = w//2, h//2
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    except:
        base_dir = os.getcwd()
    icon_path = os.path.join(base_dir, "icons", filename)
    try:
        surf = pygame.image.load(icon_path).convert_alpha()
        surf = pygame.transform.scale(surf, size)
        return surf
    except:
        if kind == "start":
            pygame.draw.polygon(surf, BLUE, [(cx-10,cy-14),(cx-10,cy+14),(cx+14,cy)])
        elif kind == "scores":
            # --- طراحی مدال طلایی ---
            pygame.draw.circle(surf, YELLOW, (cx, cy), 24)           # دایره طلایی
            pygame.draw.circle(surf, WHITE, (cx, cy), 16)            # حلقه وسط سفید
            pygame.draw.rect(surf, BROWN, (cx-4, cy+16, 8, 8))       # روبان پایین
        elif kind == "exit":
            pygame.draw.line(surf, RED, (10,10), (w-10,h-10),6)
            pygame.draw.line(surf, RED, (w-10,10), (10,h-10),6)
        elif kind == "gameover":
            pygame.draw.circle(surf, RED, (cx,cy-5), 18)
            pygame.draw.circle(surf, BLACK, (cx-6,cy-8), 4)
            pygame.draw.circle(surf, BLACK, (cx+6,cy-8), 4)
            pygame.draw.rect(surf, RED, (cx-8,cy+5,16,8))
            pygame.draw.line(surf, BLACK, (cx-6,cy+5), (cx+6,cy+5),2)
        else:
            pygame.draw.circle(surf, WHITE, (cx,cy), 10)
        return surf

# --- Snake class ---
class Snake:
    def __init__(self):
        self.body = [pygame.Vector2(5,10), pygame.Vector2(4,10), pygame.Vector2(3,10)]
        self.direction = pygame.Vector2(1,0)
        self.new_block = False

    def draw(self):
        for i, block in enumerate(self.body):
            x, y = int(block.x*CELL_SIZE), int(block.y*CELL_SIZE)
            color_factor = 0.6 + 0.4*(1 - i/len(self.body))
            color = (int(GREEN_BODY[0]*color_factor), int(GREEN_BODY[1]*color_factor), int(GREEN_BODY[2]*color_factor))
            pygame.draw.rect(screen, color, (x, y, CELL_SIZE, CELL_SIZE), border_radius=4)

    def move(self):
        body_copy = self.body[:] if self.new_block else self.body[:-1]
        new_head = body_copy[0] + self.direction
        new_head.x %= CELL_NUMBER
        new_head.y %= CELL_NUMBER
        body_copy.insert(0, new_head)
        self.body = body_copy
        self.new_block = False

    def add_block(self):
        self.new_block = True

    def check_collision(self, obstacles):
        return self.body[0] in self.body[1:] or self.body[0] in obstacles

# --- Food ---
class Food:
    def __init__(self, obstacles, snake):
        self.randomize(obstacles, snake)
        self.anim = 0
    def draw(self):
        self.anim = (self.anim+0.2)%(2*math.pi)
        scale = 0.6 + 0.4*math.sin(self.anim)
        size = int(CELL_SIZE*scale)
        x = int(self.pos.x*CELL_SIZE + (CELL_SIZE-size)/2)
        y = int(self.pos.y*CELL_SIZE + (CELL_SIZE-size)/2)
        pygame.draw.ellipse(screen, (min(255,int(RED[0]*scale*1.2)),0,0), (x-2,y-2,size+4,size+4))
        pygame.draw.ellipse(screen, RED, (x,y,size,size))
    def randomize(self, obstacles, snake):
        while True:
            pos = pygame.Vector2(random.randint(0,CELL_NUMBER-1), random.randint(0,CELL_NUMBER-1))
            if pos not in obstacles and pos not in snake.body:
                self.pos = pos
                break

# --- Obstacles ---
def generate_obstacles(count, snake):
    obs=[]
    for _ in range(count):
        while True:
            p = pygame.Vector2(random.randint(0,CELL_NUMBER-1), random.randint(0,CELL_NUMBER-1))
            if p not in snake.body:
                obs.append(p); break
    return obs
def draw_obstacles(obs):
    for o in obs:
        x,y=int(o.x*CELL_SIZE),int(o.y*CELL_SIZE)
        pygame.draw.rect(screen, PURPLE, (x,y,CELL_SIZE,CELL_SIZE), border_radius=4)

# --- Score ---
def draw_score(score):
    screen.blit(font.render(f"Score: {score}", True, WHITE), (10,10))
def save_score(score):
    try:
        with open("scores.txt","a",encoding="utf-8") as f: f.write(str(score)+"\n")
    except: pass
def show_scores():
    while True:
        screen.fill(BLACK)
        screen.blit(big_font.render("🏆 High Scores", True, YELLOW), (WIDTH//2-150, 80))
        try:
            with open("scores.txt","r",encoding="utf-8") as f:
                scores = sorted([int(x.strip()) for x in f if x.strip().isdigit()], reverse=True)
        except: scores=[]
        for i,s in enumerate(scores[:10]):
            screen.blit(font.render(f"{i+1}. {s}", True, WHITE), (WIDTH//2-40,150+i*35))
        screen.blit(font.render("Press Enter to return", True, BLUE), (WIDTH//2-130, HEIGHT-80))
        pygame.display.update()
        for e in pygame.event.get():
            if e.type==pygame.QUIT: pygame.quit(); sys.exit()
            if e.type==pygame.KEYDOWN and e.key==pygame.K_RETURN: return
        clock.tick(30)

# --- Pause ---
def pause_menu():
    opts=["Resume","Restart","Main Menu"]
    while True:
        screen.fill((15,15,25))
        t=big_font.render("⏸️ Paused",True,BLUE)
        screen.blit(t,t.get_rect(center=(WIDTH//2,120)))
        mx,my=pygame.mouse.get_pos(); sel=-1
        for i,opt in enumerate(opts):
            txt=font.render(opt,True,WHITE)
            r=txt.get_rect(center=(WIDTH//2,300+i*80))
            if r.collidepoint(mx,my):
                pygame.draw.rect(screen,YELLOW,r.inflate(20,10),border_radius=8)
                sel=i
            screen.blit(txt,r)
        pygame.display.update()
        for e in pygame.event.get():
            if e.type==pygame.QUIT: pygame.quit(); sys.exit()
            if e.type==pygame.KEYDOWN:
                if e.key in (pygame.K_UP,pygame.K_w): sel=(sel-1)%len(opts)
                if e.key in (pygame.K_DOWN,pygame.K_s): sel=(sel+1)%len(opts)
                if e.key==pygame.K_RETURN and sel!=-1: return opts[sel]
            if e.type==pygame.MOUSEBUTTONDOWN and sel!=-1: return opts[sel]
        clock.tick(30)

# --- Game Over ---
def game_over(score):
    icon = load_icon_with_fallback("gameover.png", size=(100,100), kind="gameover")
    screen.fill(BLACK)
    screen.blit(icon, icon.get_rect(center=(WIDTH/2, HEIGHT/2 - 150)))

    msg1 = big_font.render("Game Over!", True, YELLOW)
    msg2 = font.render(f"Your Score: {score}", True, WHITE)
    msg3 = font.render("Press ENTER to return", True, GRAY)
    screen.blit(msg1, msg1.get_rect(center=(WIDTH/2, HEIGHT/2 - 60)))
    screen.blit(msg2, msg2.get_rect(center=(WIDTH/2, HEIGHT/2)))
    screen.blit(msg3, msg3.get_rect(center=(WIDTH/2, HEIGHT/2 + 60)))
    pygame.display.update()

    while True:
        for e in pygame.event.get():
            if e.type==pygame.QUIT: pygame.quit(); sys.exit()
            if e.type==pygame.KEYDOWN and e.key==pygame.K_RETURN: return

# --- Game Loop ---
def game_loop():
    snake=Snake(); obs=generate_obstacles(15,snake)
    food=Food(obs,snake); score=0; speed=FPS
    while True:
        for e in pygame.event.get():
            if e.type==pygame.QUIT: pygame.quit(); sys.exit()
            if e.type==pygame.KEYDOWN:
                if e.key in (pygame.K_UP,pygame.K_w) and snake.direction.y!=1: snake.direction=pygame.Vector2(0,-1)
                if e.key in (pygame.K_DOWN,pygame.K_s) and snake.direction.y!=-1: snake.direction=pygame.Vector2(0,1)
                if e.key in (pygame.K_RIGHT,pygame.K_d) and snake.direction.x!=-1: snake.direction=pygame.Vector2(1,0)
                if e.key in (pygame.K_LEFT,pygame.K_a) and snake.direction.x!=1: snake.direction=pygame.Vector2(-1,0)
                if e.key in (pygame.K_ESCAPE,pygame.K_p):
                    act=pause_menu()
                    if act=="Resume": continue
                    if act=="Restart": return game_loop()
                    if act=="Main Menu": return
        snake.move()
        if snake.body[0]==food.pos:
            snake.add_block(); food.randomize(obs,snake)
            score+=1; speed=10+score//4
        if snake.check_collision(obs):
            save_score(score); game_over(score); return
        screen.fill(BLACK)
        draw_obstacles(obs); food.draw(); snake.draw(); draw_score(score)
        pygame.display.update(); clock.tick(speed)

# --- Main Menu ---
def main_menu():
    start_icon=load_icon_with_fallback("start.png",kind="start")
    score_icon=load_icon_with_fallback("scores.png",kind="scores")  # حالا مدال طلایی
    exit_icon=load_icon_with_fallback("exit.png",kind="exit")

    opts=[(start_icon,"Start Game"),(score_icon,"High Scores"),(exit_icon,"Exit")]
    sel=-1
    while True:
        screen.fill((15,15,25))
        t=big_font.render("🐍 Snake",True,GREEN_HEAD)
        screen.blit(t,t.get_rect(center=(WIDTH//2,120)))
        mx,my=pygame.mouse.get_pos(); sel=-1
        for i,(icon,label) in enumerate(opts):
            y=280+i*100
            text=font.render(label,True,WHITE)
            ir=icon.get_rect(center=(WIDTH//2-100,y))
            tr=text.get_rect(center=(WIDTH//2+40,y))
            rect=pygame.Rect(ir.left-20,y-30,280,60)
            if rect.collidepoint(mx,my):
                pygame.draw.rect(screen,YELLOW,rect,border_radius=12)
                sel=i
            screen.blit(icon,ir); screen.blit(text,tr)
        pygame.display.update()
        for e in pygame.event.get():
            if e.type==pygame.QUIT: pygame.quit(); sys.exit()
            if e.type==pygame.KEYDOWN:
                if e.key in (pygame.K_UP,pygame.K_w): sel=(sel-1)%len(opts)
                if e.key in (pygame.K_DOWN,pygame.K_s): sel=(sel+1)%len(opts)
                if e.key==pygame.K_RETURN and sel!=-1:
                    if sel==0: game_loop()
                    elif sel==1: show_scores()
                    elif sel==2: pygame.quit(); sys.exit()
            if e.type==pygame.MOUSEBUTTONDOWN and sel!=-1:
                if sel==0: game_loop()
                elif sel==1: show_scores()
                elif sel==2: pygame.quit(); sys.exit()
        clock.tick(30)

# --- Run ---
if __name__=="__main__":
    main_menu()
