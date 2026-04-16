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
big_font=pygame.font.Font(None,40)

state="MENU"
mode=None

input_text=""
input_stage="MEMORY"
input_action="ALLOCATE"

file_name=""
file_size=0
current_file_name=None
current_file_size=None

status_msg=""

memories={"CONTIGUOUS":[], "LINKED":[], "INDEXED":[]}
files={"CONTIGUOUS":{}, "LINKED":{}, "INDEXED":{}}
file_colors={}

link_animation=[]
index_visual=[]

#Button
class Button:
    def __init__(self,text,x,y,w,h,color):
        self.text=text
        self.rect=pygame.Rect(x,y,w,h)
        self.color=color

    def draw(self):
        mouse=pygame.mouse.get_pos()

        # Hover effect
        if self.rect.collidepoint(mouse):
            draw_color=(self.color[0]-20,self.color[1]-20,self.color[2]-20)
        else:
            draw_color=self.color

        pygame.draw.rect(screen,draw_color,self.rect,border_radius=12)
        pygame.draw.rect(screen,BLACK,self.rect,2,border_radius=12)

        txt=font.render(self.text,True,BLACK)
        screen.blit(txt,(self.rect.x+20,self.rect.y+10))

    def is_clicked(self,pos):
        return self.rect.collidepoint(pos)
    
# MENU
def draw_menu():
    screen.fill((245,245,245))

    # Title
    title=big_font.render("File Allocation Visualizer",True,(30,30,30))
    screen.blit(title,(350,120))

    subtitle=font.render("Select Allocation Method",True,(80,80,80))
    screen.blit(subtitle,(520,170))

    # Buttons
    global btn1,btn2,btn3,btn4

    btn1=Button("Contiguous Allocation",450,250,300,50,(180,220,255))
    btn2=Button("Linked Allocation",450,320,300,50,(180,255,200))
    btn3=Button("Indexed Allocation",450,390,300,50,(255,220,180))
    btn4=Button("Exit",450,460,300,50,(255,180,180))

    btn1.draw()
    btn2.draw()
    btn3.draw()
    btn4.draw()

# -------- RESET -------- #
def reset_mode(m):
    memories[m]=[]
    files[m]={}
    file_colors.clear()
    clear_current_allocation()
    global link_animation,index_visual,status_msg,input_text,input_stage,input_action,file_name,file_size
    link_animation=[]
    index_visual=[]
    status_msg=""
    input_text=""
    input_stage="MEMORY"
    input_action="ALLOCATE"
    file_name=""
    file_size=0

# -------- UTIL -------- #
def safe_int(v):
    try: return int(v)
    except: return None

def get_color():
    return (random.randint(80,255),random.randint(80,255),random.randint(80,255))

def clear_current_allocation():
    global current_file_name,current_file_size
    current_file_name=None
    current_file_size=None

def set_current_allocation(name,size):
    global current_file_name,current_file_size
    current_file_name=name
    current_file_size=size

# -------- DRAW -------- #
def draw_title():
    title_map={
        "CONTIGUOUS":"Contiguous Allocation",
        "LINKED":"Linked Allocation",
        "INDEXED":"Indexed Allocation"
    }
    txt=big_font.render(title_map[mode],True,BLACK)
    screen.blit(txt,(400,20))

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
        pygame.draw.circle(screen,(0,0,255),(x2,y2),5)

def draw_index():
    for (idx,blocks) in index_visual:
        x1=50+(idx%14)*65+25
        y1=80+(idx//14)*65+25

        for b in blocks:
            x2=50+(b%14)*65+25
            y2=80+(b//14)*65+25

            pygame.draw.line(screen,(255,140,0),(x1,y1),(x2,y2),2)

# -------- TEXT WRAP -------- #
def draw_wrapped(text,x,y,max_w):
    words=text.split(" ")
    line=""
    dy=0
    for w in words:
        test=line+" "+w if line else w
        if font.size(test)[0]<max_w:
            line=test
        else:
            screen.blit(font.render(line,True,BLACK),(x,y+dy))
            dy+=22
            line=w
    if line:
        screen.blit(font.render(line,True,BLACK),(x,y+dy))

# -------- PANELS -------- #
def draw_panels():
    pygame.draw.rect(screen,(240,240,240),(950,60,300,120))
    pygame.draw.rect(screen,BLACK,(950,60,300,120),2)

    screen.blit(font.render("Current",True,BLACK),(960,70))
    name_text=current_file_name if current_file_name is not None else "None"
    size_text=current_file_size if current_file_size is not None else "None"
    screen.blit(font.render(f"Name: {name_text}",True,BLACK),(960,100))
    screen.blit(font.render(f"Size: {size_text}",True,BLACK),(960,125))

    pygame.draw.rect(screen,(240,240,240),(950,220,300,400))
    pygame.draw.rect(screen,BLACK,(950,220,300,400),2)

    screen.blit(font.render("Past Allocations",True,BLACK),(960,230))

    y=260
    for fname,blocks in files[mode].items():
        color=file_colors.get(fname,(0,0,0))
        pygame.draw.rect(screen,color,(960,y,12,12))

        if mode=="CONTIGUOUS":
            txt=f"{fname}: {blocks[0]}-{blocks[-1]}"
        elif mode=="INDEXED":
            idx=blocks[0]
            data=blocks[1]
            txt=f"{fname}: IDX {idx} -> {data}"
        else:
            txt=f"{fname}: {blocks}"

        draw_wrapped(txt,980,y,250)
        y+=40

# -------- INPUT -------- #
def draw_input():
    pygame.draw.rect(screen,(220,220,220),(300,630,600,35))
    pygame.draw.rect(screen,BLACK,(300,630,600,35),2)

    if input_stage=="MEMORY":
        label="Enter Memory Size (max 100): "
    elif input_stage=="NAME":
        label="Enter File Name (DEL/EDIT name): "
    else:
        label="Enter New Total Size: " if input_action=="EDIT" else "Enter File Size: "

    screen.blit(font.render(label+input_text,True,BLACK),(310,635))
    screen.blit(font.render(status_msg,True,(200,0,0)),(300,600))

    screen.blit(font.render("ESC = Menu",True,(0,0,200)),(20,650))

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
            set_current_allocation(file_name,file_size)
            status_msg="Allocated"
            return
    clear_current_allocation()
    status_msg="No contiguous space"

def allocate_linked():
    global status_msg,link_animation
    mem=memories[mode]

    free=[i for i in range(len(mem)) if mem[i] is None]
    if len(free)<file_size:
        clear_current_allocation()
        status_msg="Memory Full"
        return

    color=get_color()
    file_colors[file_name]=color

    chosen=random.sample(free,file_size)
    for b in chosen:
        mem[b]=(file_name,color)

    files[mode][file_name]=chosen

    link_animation=[]
    for b in chosen:
        link_animation.append(b)
        redraw()
        time.sleep(0.4)   #slower animation

    set_current_allocation(file_name,file_size)
    status_msg="Allocated"

def allocate_indexed():
    global status_msg,index_visual

    mem=memories[mode]
    free=[i for i in range(len(mem)) if mem[i] is None]

    if len(free)<file_size+1:
        clear_current_allocation()
        status_msg="Memory Full"
        return

    index_visual=[]  # clear old visualization

    color=get_color()
    file_colors[file_name]=color

    idx=free.pop(0)
    blocks=random.sample(free,file_size)

    mem[idx]=("IDX",(255,165,0))
    for b in blocks:
        mem[b]=(file_name,color)

    files[mode][file_name]=(idx,blocks)
    index_visual.append((idx,blocks))

    set_current_allocation(file_name,file_size)
    status_msg="Allocated"

def edit_contiguous(name,new_size):
    global status_msg
    mem=memories[mode]
    old_blocks=files[mode][name]
    old_size=len(old_blocks)
    color=file_colors[name]

    if new_size==old_size:
        set_current_allocation(name,new_size)
        status_msg="Size unchanged"
        return

    if new_size<old_size:
        for b in old_blocks[new_size:]:
            mem[b]=None
        files[mode][name]=old_blocks[:new_size]
        set_current_allocation(name,new_size)
        status_msg="Edited"
        return

    for b in old_blocks:
        mem[b]=None

    target_blocks=None
    for i in range(len(mem)-new_size+1):
        if all(mem[j] is None for j in range(i,i+new_size)):
            target_blocks=list(range(i,i+new_size))
            break

    if target_blocks is None:
        for b in old_blocks:
            mem[b]=(name,color)
        status_msg="No contiguous space for edit"
        set_current_allocation(name,old_size)
        return

    for b in target_blocks:
        mem[b]=(name,color)
    files[mode][name]=target_blocks
    set_current_allocation(name,new_size)
    status_msg="Edited"

def edit_linked(name,new_size):
    global status_msg,link_animation
    mem=memories[mode]
    old_blocks=files[mode][name]
    old_size=len(old_blocks)
    color=file_colors[name]

    if new_size==old_size:
        set_current_allocation(name,new_size)
        status_msg="Size unchanged"
        return

    if new_size<old_size:
        keep_blocks=old_blocks[:new_size]
        remove_blocks=old_blocks[new_size:]
        for b in remove_blocks:
            mem[b]=None
        files[mode][name]=keep_blocks
        link_animation=keep_blocks[:]
        set_current_allocation(name,new_size)
        status_msg="Edited"
        return

    extra_needed=new_size-old_size
    free=[i for i in range(len(mem)) if mem[i] is None]
    if len(free)<extra_needed:
        status_msg="Not enough space to edit"
        set_current_allocation(name,old_size)
        return

    new_blocks=random.sample(free,extra_needed)
    for b in new_blocks:
        mem[b]=(name,color)

    files[mode][name]=old_blocks+new_blocks
    link_animation=files[mode][name][:]
    set_current_allocation(name,new_size)
    status_msg="Edited"

def edit_indexed(name,new_size):
    global status_msg,index_visual
    mem=memories[mode]
    idx,old_blocks=files[mode][name]
    old_size=len(old_blocks)
    color=file_colors[name]

    if new_size==old_size:
        index_visual=[(idx,old_blocks)]
        set_current_allocation(name,new_size)
        status_msg="Size unchanged"
        return

    if new_size<old_size:
        keep_blocks=old_blocks[:new_size]
        remove_blocks=old_blocks[new_size:]
        for b in remove_blocks:
            mem[b]=None
        files[mode][name]=(idx,keep_blocks)
        index_visual=[(idx,keep_blocks)]
        set_current_allocation(name,new_size)
        status_msg="Edited"
        return

    extra_needed=new_size-old_size
    free=[i for i in range(len(mem)) if mem[i] is None]
    if len(free)<extra_needed:
        status_msg="Not enough space to edit"
        index_visual=[(idx,old_blocks)]
        set_current_allocation(name,old_size)
        return

    new_blocks=random.sample(free,extra_needed)
    for b in new_blocks:
        mem[b]=(name,color)

    all_blocks=old_blocks+new_blocks
    files[mode][name]=(idx,all_blocks)
    index_visual=[(idx,all_blocks)]
    set_current_allocation(name,new_size)
    status_msg="Edited"

def edit_file(name,new_size):
    if name not in files[mode]:
        clear_current_allocation()
        return "File Not Found"
    if new_size<=0:
        return "Invalid size"

    if mode=="CONTIGUOUS":
        edit_contiguous(name,new_size)
    elif mode=="LINKED":
        edit_linked(name,new_size)
    else:
        edit_indexed(name,new_size)
    return status_msg

def delete_file(name):
    global status_msg,link_animation,index_visual

    if name not in files[mode]:
        status_msg="File Not Found"
        return

    mem=memories[mode]

    if mode=="INDEXED":
        idx,blocks=files[mode][name]
        mem[idx]=None
        for b in blocks:
            mem[b]=None
        index_visual=[]
    else:
        for b in files[mode][name]:
            mem[b]=None

    if mode=="LINKED":
        link_animation=[]

    del files[mode][name]
    file_colors.pop(name,None)
    if current_file_name==name:
        clear_current_allocation()

    status_msg="Deleted"

# -------- REDRAW -------- #
def redraw():
    screen.fill(WHITE)
    draw_title()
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
        draw_menu()
    else:
        draw_title()
        draw_memory()
        draw_links()
        draw_index()
        draw_panels()
        draw_input()

    for event in pygame.event.get():

        if event.type==pygame.MOUSEBUTTONDOWN:
            if state=="MENU":

                if btn1.is_clicked(event.pos):
                    mode="CONTIGUOUS"; reset_mode(mode)
                    state="RUN"; input_stage="MEMORY"; input_text=""

                elif btn2.is_clicked(event.pos):
                    mode="LINKED"; reset_mode(mode)
                    state="RUN"; input_stage="MEMORY"; input_text=""

                elif btn3.is_clicked(event.pos):
                    mode="INDEXED"; reset_mode(mode)
                    state="RUN"; input_stage="MEMORY"; input_text=""

                elif btn4.is_clicked(event.pos):
                    pygame.quit(); sys.exit()

        if event.type==pygame.QUIT:
            pygame.quit(); sys.exit()

        if event.type==pygame.KEYDOWN:

            if state=="MENU":
                if event.key==pygame.K_1:
                    mode="CONTIGUOUS"; reset_mode(mode)
                    state="RUN"; input_stage="MEMORY"; input_text=""
                elif event.key==pygame.K_2:
                    mode="LINKED"; reset_mode(mode)
                    state="RUN"; input_stage="MEMORY"; input_text=""
                elif event.key==pygame.K_3:
                    mode="INDEXED"; reset_mode(mode)
                    state="RUN"; input_stage="MEMORY"; input_text=""
                elif event.key==pygame.K_4:
                    pygame.quit(); sys.exit()

            else:
                if event.key==pygame.K_ESCAPE:
                    clear_current_allocation()
                    input_action="ALLOCATE"
                    state="MENU"

                elif event.key==pygame.K_BACKSPACE:
                    input_text=input_text[:-1]

                elif event.key==pygame.K_RETURN:

                    if input_stage=="MEMORY":
                        val=safe_int(input_text)
                        if val and 1<=val<=100:
                            memories[mode]=[None]*val
                            clear_current_allocation()
                            input_stage="NAME"
                            input_action="ALLOCATE"
                            status_msg=""
                        else:
                            status_msg="Invalid (1-100 only)"
                        input_text=""

                    elif input_stage=="NAME":

                        if input_text.startswith("DEL"):
                            parts=input_text.split()
                            if len(parts)>1:
                                delete_file(parts[1])
                            else:
                                status_msg="Use DEL name"
                            input_action="ALLOCATE"
                            input_stage="NAME"
                            file_name=""
                            input_text=""
                            continue

                        if input_text.startswith("EDIT"):
                            parts=input_text.split()
                            if len(parts)>1:
                                if parts[1] in files[mode]:
                                    file_name=parts[1]
                                    input_action="EDIT"
                                    input_stage="SIZE"
                                    status_msg=f"Editing {file_name}: enter new total size"
                                else:
                                    status_msg="File Not Found"
                            else:
                                status_msg="Use EDIT name"
                            input_text=""
                            continue

                        if input_text=="":
                            status_msg="Enter name"
                            continue

                        if input_text in files[mode]:
                            status_msg="Duplicate name ❌"
                            input_text=""
                            continue

                        file_name=input_text
                        input_action="ALLOCATE"
                        input_text=""
                        input_stage="SIZE"

                    else:
                        val=safe_int(input_text)
                        if val and val>0:
                            file_size=val

                            if input_action=="EDIT":
                                status_msg=edit_file(file_name,file_size)
                            else:
                                if mode=="CONTIGUOUS": allocate_contiguous()
                                elif mode=="LINKED": allocate_linked()
                                else: allocate_indexed()

                            input_stage="NAME"
                            input_action="ALLOCATE"
                        else:
                            status_msg="Invalid size"

                        input_text=""

        elif event.type==pygame.TEXTINPUT:
            input_text+=event.text

    pygame.display.update()
