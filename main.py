import pygame
import sys
import random
import time

pygame.init()

WIDTH, HEIGHT = 1300, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("File Allocation Visualizer")

WHITE=(255,255,255)
BLACK=(0,0,0)
GRAY=(220,220,220)

font=pygame.font.Font(None,24)
big_font=pygame.font.Font(None,38)

state="MENU"
mode=None

input_text=""
input_stage="MEMORY"

file_name=""
file_size=0

status_msg=""

memories={"CONTIGUOUS":[], "LINKED":[], "INDEXED":[]}
files={"CONTIGUOUS":{}, "LINKED":{}, "INDEXED":{}}
file_colors={}

links={}
index_map={}
link_animation=[]

# -------- UTIL -------- #
def safe_int(v):
    try: return int(v)
    except: return None

def get_color():
    return (random.randint(80,255),random.randint(80,255),random.randint(80,255))

# -------- DRAW -------- #
def draw_memory():
    mem=memories[mode]

    for i in range(len(mem)):
        x=50+(i%14)*65
        y=80+(i//14)*65

        rect=pygame.Rect(x,y,50,50)
        color=GRAY if mem[i] is None else mem[i][1]

        pygame.draw.rect(screen,color,rect)
        pygame.draw.rect(screen,BLACK,rect,2)

        num=font.render(str(i),True,BLACK)
        screen.blit(num,(x+12,y-18))

def draw_links():
    for i in range(len(link_animation)-1):
        b=link_animation[i]
        n=link_animation[i+1]

        x1=50+(b%14)*65+25
        y1=80+(b//14)*65+25

        x2=50+(n%14)*65+25
        y2=80+(n//14)*65+25

        pygame.draw.line(screen,(0,0,255),(x1,y1),(x2,y2),2)

        # arrow head
        pygame.draw.circle(screen,(0,0,255),(x2,y2),4)

def draw_index():
    for fname,(idx,blocks) in index_map.items():

        x1=50+(idx%14)*65+25
        y1=80+(idx//14)*65+25

        for b in blocks:
            x2=50+(b%14)*65+25
            y2=80+(b//14)*65+25

            pygame.draw.line(screen,(255,140,0),(x1,y1),(x2,y2),2)

# -------- TEXT WRAP -------- #
def draw_wrapped_text(text,x,y,max_width):
    words=text.split(" ")
    lines=[]
    current=""

    for word in words:
        test=current+" "+word if current else word
        if font.size(test)[0] < max_width:
            current=test
        else:
            lines.append(current)
            current=word
    lines.append(current)

    for i,l in enumerate(lines):
        screen.blit(font.render(l,True,BLACK),(x,y+i*22))

# -------- PANELS -------- #
def draw_panels():
    # Current
    pygame.draw.rect(screen,(240,240,240),(950,50,300,120))
    pygame.draw.rect(screen,BLACK,(950,50,300,120),2)

    screen.blit(font.render("Current",True,BLACK),(960,60))
    screen.blit(font.render(f"Name: {file_name}",True,BLACK),(960,90))
    screen.blit(font.render(f"Size: {file_size}",True,BLACK),(960,115))

    # Past
    pygame.draw.rect(screen,(240,240,240),(950,200,300,400))
    pygame.draw.rect(screen,BLACK,(950,200,300,400),2)

    screen.blit(font.render("Past Allocations",True,BLACK),(960,210))

    y=240
    for fname,blocks in files[mode].items():

        color=file_colors.get(fname,(0,0,0))
        pygame.draw.rect(screen,color,(960,y,12,12))

        if mode=="CONTIGUOUS":
            text=f"{fname}: {blocks[0]}-{blocks[-1]}"
        elif mode=="INDEXED":
            idx=index_map[fname][0]
            text=f"{fname}: IDX {idx} -> {blocks}"
        else:
            text=f"{fname}: {blocks}"

        draw_wrapped_text(text,980,y,250)
        y+=40

# -------- INPUT -------- #
def draw_input():
    pygame.draw.rect(screen,(220,220,220),(300,630,600,35))
    pygame.draw.rect(screen,BLACK,(300,630,600,35),2)

    if input_stage=="MEMORY":
        label="Enter Memory Size: "
    elif input_stage=="NAME":
        label="Enter File Name (DEL name): "
    else:
        label="Enter File Size: "

    screen.blit(font.render(label+input_text,True,BLACK),(310,635))
    screen.blit(font.render(status_msg,True,(200,0,0)),(300,600))

    screen.blit(font.render("Press ESC to go Menu",True,(0,0,200)),(20,650))

# -------- LOGIC -------- #
def allocate_contiguous():
    global status_msg
    mem=memories[mode]

    for i in range(len(mem)-file_size+1):
        if all(mem[j] is None for j in range(i,i+file_size)):
            color=get_color()
            file_colors[file_name]=color

            for j in range(i,i+file_size):
                mem[j]=(file_name,color)

            files[mode][file_name]=list(range(i,i+file_size))
            status_msg="Allocated"
            return
    status_msg="No contiguous space"

def allocate_linked():
    global status_msg, link_animation

    mem=memories[mode]
    free=[i for i in range(len(mem)) if mem[i] is None]

    if len(free)<file_size:
        status_msg="Memory Full"
        return

    color=get_color()
    file_colors[file_name]=color

    chosen=random.sample(free,file_size)

    for b in chosen:
        mem[b]=(file_name,color)

    files[mode][file_name]=chosen

    # animation
    link_animation=[]
    for b in chosen:
        link_animation.append(b)
        redraw()
        time.sleep(0.2)

    status_msg="Allocated"

def allocate_indexed():
    global status_msg

    mem=memories[mode]
    free=[i for i in range(len(mem)) if mem[i] is None]

    if len(free)<file_size+1:
        status_msg="Memory Full"
        return

    color=get_color()
    file_colors[file_name]=color

    idx=free.pop(0)
    blocks=random.sample(free,file_size)

    mem[idx]=("IDX",(255,165,0))
    for b in blocks:
        mem[b]=(file_name,color)

    index_map[file_name]=(idx,blocks)
    files[mode][file_name]=blocks

    status_msg="Allocated"

def delete_file(name):
    global status_msg, link_animation

    if name not in files[mode]:
        status_msg="File Not Found"
        return

    for b in files[mode][name]:
        memories[mode][b]=None

    if mode=="INDEXED":
        idx,_=index_map[name]
        memories[mode][idx]=None
        del index_map[name]

    if mode=="LINKED":
        link_animation=[]

    del files[mode][name]
    file_colors.pop(name,None)

    status_msg="Deleted"

# -------- REDRAW -------- #
def redraw():
    screen.fill(WHITE)
    draw_memory()
    draw_links()
    draw_index()
    draw_panels()
    draw_input()
    pygame.display.update()

# -------- MAIN -------- #
while True:
    screen.fill(WHITE)

    if state=="MENU":
        screen.blit(big_font.render("File Allocation Visualizer",True,BLACK),(400,100))
        screen.blit(font.render("1. Contiguous  2. Linked  3. Indexed  4. Exit",True,BLACK),(350,300))

    else:
        draw_memory()
        draw_links()
        draw_index()
        draw_panels()
        draw_input()

    for event in pygame.event.get():

        if event.type==pygame.QUIT:
            pygame.quit(); sys.exit()

        if event.type==pygame.KEYDOWN:

            if state=="MENU":
                if event.key==pygame.K_1: mode="CONTIGUOUS"; state="RUN"
                elif event.key==pygame.K_2: mode="LINKED"; state="RUN"
                elif event.key==pygame.K_3: mode="INDEXED"; state="RUN"
                elif event.key==pygame.K_4: pygame.quit(); sys.exit()

            else:
                if event.key==pygame.K_ESCAPE:
                    state="MENU"
                    input_stage="MEMORY"
                    input_text=""

                elif event.key==pygame.K_BACKSPACE:
                    input_text=input_text[:-1]

                elif event.key==pygame.K_RETURN:

                    if input_stage=="MEMORY":
                        val=safe_int(input_text)
                        if val:
                            memories[mode]=[None]*val
                            input_stage="NAME"
                        else:
                            status_msg="Invalid memory"
                        input_text=""

                    elif input_stage=="NAME":

                        if input_text.startswith("DEL"):
                            parts=input_text.split()
                            if len(parts)>1:
                                delete_file(parts[1])
                            else:
                                status_msg="Use DEL name"
                            input_text=""
                            continue

                        if input_text=="":
                            status_msg="Enter name"
                            continue

                        file_name=input_text
                        input_text=""
                        input_stage="SIZE"

                    else:
                        val=safe_int(input_text)
                        if val:
                            file_size=val

                            if mode=="CONTIGUOUS": allocate_contiguous()
                            elif mode=="LINKED": allocate_linked()
                            else: allocate_indexed()

                            input_stage="NAME"
                        else:
                            status_msg="Invalid size"

                        input_text=""

                else:
                    input_text+=event.unicode

    pygame.display.update()
