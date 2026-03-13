import base64
import io
import os
import time 
import threading
import pygame
import random
from flask  import Flask, render_template
from flask_socketio import SocketIO, emit
pygame.init()
pygame.mixer.init()
screen=pygame.display.set_mode((640,480))
pygame.display.set_caption("pokemon")
clock=pygame.time.Clock()
user_x,user_y=100,200
cpu_x,cpu_y=440,200
user_speed=2
cpu_speed=2
user_dx, user_dy= 1,0
cpu_dx, cpu_dy= 1,0 
user_dy_time=0
cpu_dy_time=0
screen=pygame.display.set_mode((640, 480))
pygame.display.set_caption("Battle Game")
userimage=pygame.image.load('assets/pokemon.png').convert_alpha()
cpuimage=pygame.image.load('assets/pokemon2.png').convert_alpha()
sound=pygame.mixer.Sound("assets/white_records-echoes-of-bach-badinerie-bwv-1067-background-music-for-video-25-sec-409832.mp3")
sound.set_volume(0.05)
sound.play(-1)
score=0
win_score=50
colide=0
ddg=70
start_time=time.time()
size=(200,180)
size2=(100,100)
userimage=pygame.transform.scale(userimage,size)
cpuimage=pygame.transform.scale(cpuimage,size2)
dark_green=(0,100,0)
light_green=(144,238,144)
blue=(0,0,255)
red=(255,0,0)
pink=(255,182,193)
user_hp=100
cpu_hp=100
user_rect = pygame.Rect(user_x, user_y,size[0], size[1])
user_attack= None
turn_pending=True
game_over=False
max_hp=100
app=Flask(__name__)
socketio=SocketIO(app)

@socketio.on('use_attack')
def haandle_use_attack(data):
    global user_attack, turn_pending
    if turn_pending and not game_over:
        user_attack = data['attack']
        turn_pending = False

def random_move(x, y, dx, dy, speed, timer) :
    timer-=1
    if timer<=0:
        dx = random.choice([-1,0,1])
        dy = random.choice([-1,0,1])
        timer= random.randint(30,90)

    x+=dx*speed
    y+=dy*speed

    x=max(0, min(x, 640-size[0]))
    y=max(0, min(y, 480-size[1]))
    x=max(0, min(x, 640-size2[0]))
    y=max(0, min(y, 480-size2[1]))
    return x, y, dx, dy, timer
font=pygame.font.Font(None,20)
def game_loop() :
    global user_x, user_y, cpu_x, cpu_y
    global user_dx, user_dy, cpu_dx, cpu_dy
    global user_dy_time, cpu_dy_time
    global score,colide
    global user_hp, cpu_hp, user_attack, turn_pending, game_over 
    running=True
    while running:
        clock.tick(60)
        decor_time=time.time()-start_time
        rest_time=max(0,int(ddg-decor_time))
        if rest_time<=0 and not game_over:
            game_over=True
        for event in pygame.event.get():
            if event.type== pygame.QUIT:
                running=False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if user_rect.collidepoint(event.pos):
                    score +=1
                    if score>=win_score:
                        game_over=True
                    user_x=random.randint(0,640-size[0])
                    user_y=random.randint(0,480-size[1])
        user_x,user_y, user_dx, user_dy, user_dy_time=random_move( user_x,user_y, user_dx, user_dy,user_speed, user_dy_time)
        cpu_x,cpu_y, cpu_dx, cpu_dy, cpu_dy_time=random_move( cpu_x,cpu_y, cpu_dx, cpu_dy,user_speed, cpu_dy_time)
        cpu_rect=pygame.Rect(cpu_x,cpu_y,size2[0],size2[1])
        if colide > 0:
            colide-=1
        if user_rect.colliderect(cpu_rect) and not game_over and colide==0:
            score-=1
            if score<0:
                score=0
            colide=30
        screen.fill(dark_green)
        screen.blit(userimage,(50,200))
        screen.blit(cpuimage,(440,200))
        pygame.draw.rect(screen, red, (100, 180, 100, 10))
        pygame.draw.rect(screen, pink, (100, 180, user_hp, 10))
        pygame.draw.rect(screen, red, (440, 180, 100, 10))
        pygame.draw.rect(screen, pink, (440, 180, cpu_hp, 10))
        
        if user_attack and not game_over:
            if user_attack=='enfrentar':
                cpu_hp-=10
            elif user_attack=='fogo':
                cpu_hp-=20
            
            if cpu_hp<=0:
                cpu_hp=0
                game_over=True

            if not game_over:
                cpu_choice=random.choice(['enfrentar', 'fogo'])
                if cpu_choice=='enfrentar':
                    user_hp-=10
                else:
                    user_hp-=20
            user_hp=max(0,user_hp)
            cpu_hp=max(0,cpu_hp)

            if user_hp<=0:
                user_hp=0
                game_over=True
            
            user_attack=None
            if not game_over:
                turn_pending=True
        user_rect.topleft=(user_x,user_y)
       
        screen.fill(dark_green)
        screen.blit(userimage,(user_x, user_y))
        screen.blit(cpuimage,(cpu_x, cpu_y))
        score_text=font.render(f"pontos: {score}",True,(0,0,0))
        screen.blit(score_text,(10,10))
        timer_text=font.render(f"tempo: {rest_time}", True,(0,0,0))
        screen.blit(timer_text,(500,10))
        if game_over:
            if score>= win_score:
                win_text=font.render("you won",True,(0,0,0))
            else: 
                win_text=font.render("game over",True,(0,0,0))
            screen.blit(win_text,(200,200))
        pygame.display.flip()

    pygame.quit()
game_loop()