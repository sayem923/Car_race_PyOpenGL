from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import sys
import math
import winsound  # এক্সট্রা লাইব্রেরি ইনস্টল করা ছাড়াই সাউন্ড ইফেক্ট দেওয়ার জন্য বিল্ট-ইন লাইব্রেরি

WIDTH, HEIGHT = 600, 700

# Game States: 'MENU', 'PLAYING', 'GAMEOVER'
game_state = 'MENU'

# Player Configuration
player_x = 300
player_y = 100
player_speed = 6

# Enemy Car Configuration
enemy_x = random.randint(220, 380)
enemy_y = 700
enemy_speed = 5

# Road Scenery Animation
road_offset = 0
score = 0
wind = None

# Bezier Curve Control Points for Decorative Winding Side Railing
bezier_pts = [[80, 0], [20, 200], [120, 400], [50, 700]]

# কী করছে: গেমের বিভিন্ন ইভেন্টে (যেমন: গাড়ি চলা, স্কোর হওয়া, ক্র্যাশ করা) সাউন্ড প্লে করছে
# কেন লাগছে: গেমের অডিও-ভিজ্যুয়াল এক্সপেরিয়েন্স উন্নত করার জন্য এবং ভাইভায় বোনাস মার্কস পাওয়ার জন্য
# real world-এ এটা কোথায় দেখা যায়: যেকোনো আর্কেড বা কমার্শিয়াল গেমের অডিও ইঞ্জিনে
def play_sound(event):
    if event == 'score':
        # ছোট একটি হাই-পিচ বিপ সাউন্ড (১০০০ হার্টজ, ১০০ মিলিমেকেন্ড)
        winsound.Beep(1000, 100)
    elif event == 'crash':
        # লো-পিচ ক্র্যাশ সাউন্ড (৩৭ হার্টজ, ৫০০ মিলিমেকেন্ড)
        winsound.Beep(150, 500)
    elif event == 'menu_select':
        # মেনু সিলেক্ট করার সাউন্ড
        winsound.Beep(600, 150)

# কী করছে: গেমের যাবতীয় টেক্সট UI স্ক্রিনে রেন্ডার করছে
# কেন লাগছে: প্লেয়ারকে মেইন মেনু, লাইভ স্কোর এবং গেম ওভার স্ক্রিনের তথ্য দেখানোর জন্য
# real world-এ এটা কোথায় দেখা যায়: যেকোনো গেমের HUD (Heads-Up Display) বা মেনু সিস্টেমে
def draw_ui_text(text, x, y, r=1.0, g=1.0, b=1.0):
    glColor3f(r, g, b)
    glRasterPos2f(x, y)
    for char in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))

# কী করছে: ৪টি কন্ট্রোল পয়েন্ট ব্যবহার করে গাণিতিক সূত্রের মাধ্যমে একটি মসৃণ বাঁকানো নদী আঁকছে
# কেন লাগছে: প্রজেক্টে বেজিয়ার কার্ভের রিকোয়ারমেন্ট পূরণ করা এবং সাইড সিনারিকে সুন্দর করার জন্য
# real world-এ এটা কোথায় দেখা যায়: গেমের ম্যাপ ডিজাইন বা ভেক্টর গ্রাফিক্স সফটওয়্যারে
def draw_scenic_bezier_rail():
    glColor3f(0.0, 0.8, 0.8) # সায়ান কালার নদী
    glLineWidth(3.0)
    glBegin(GL_LINE_STRIP)
    steps = 50
    for i in range(steps + 1):
        t = i / steps
        # Cubic Bezier Equation
        x = (1-t)**3 * bezier_pts[0][0] + 3*(1-t)**2 * t * bezier_pts[1][0] + 3*(1-t) * t**2 * bezier_pts[2][0] + t**3 * bezier_pts[3][0]
        y = (1-t)**3 * bezier_pts[0][1] + 3*(1-t)**2 * t * bezier_pts[1][1] + 3*(1-t) * t**2 * bezier_pts[2][1] + t**3 * bezier_pts[3][1]
        glVertex2f(x, y)
    glEnd()

# কী করছে: জ্যামিতিক শেপ জোড়া দিয়ে হেডলাইট, স্পয়লার ও চাকা সহ একটি স্পোর্টস কার আঁকছে
# কেন লাগছে: গেমের ভিজ্যুয়াল কোয়ালিটি আকর্ষণীয় করার জন্য
# real world-এ এটা কোথায় দেখা যায়: ২D রেসিং গেমের স্প্রাইট ডিজাইনে
def draw_professional_car(x, y, is_player):
    if is_player:
        glColor3f(0.0, 0.5, 1.0) # প্লেয়ার কার: নীল
    else:
        glColor3f(0.9, 0.1, 0.1) # শত্রু কার: লাল

    # ১. মেইন বডি (Chassis)
    glBegin(GL_QUADS)
    glVertex2f(x - 22, y)
    glVertex2f(x + 22, y)
    glVertex2f(x + 22, y + 65)
    glVertex2f(x - 22, y + 65)
    glEnd()

    # ২. কেবিন ও উইন্ডশিল্ড (Glass)
    glColor3f(0.8, 0.9, 1.0)
    glBegin(GL_QUADS)
    glVertex2f(x - 16, y + 20)
    glVertex2f(x + 16, y + 20)
    glVertex2f(x + 14, y + 45)
    glVertex2f(x - 14, y + 45)
    glEnd()

    # ৩. চাকা (Black Tyres)
    glColor3f(0.1, 0.1, 0.1)
    glBegin(GL_QUADS)
    # Front Wheels
    glVertex2f(x - 26, y + 45); glVertex2f(x - 22, y + 45); glVertex2f(x - 22, y + 58); glVertex2f(x - 26, y + 58)
    glVertex2f(x + 22, y + 45); glVertex2f(x + 26, y + 45); glVertex2f(x + 26, y + 58); glVertex2f(x + 22, y + 58)
    # Rear Wheels
    glVertex2f(x - 26, y + 8); glVertex2f(x - 22, y + 8); glVertex2f(x - 22, y + 21); glVertex2f(x - 26, y + 21)
    glVertex2f(x + 22, y + 8); glVertex2f(x + 26, y + 8); glVertex2f(x + 26, y + 21); glVertex2f(x + 22, y + 21)
    glEnd()

    # ৪. স্পোর্টস স্পয়লার (Rear Spoiler)
    if is_player: glColor3f(0.0, 0.3, 0.8)
    else: glColor3f(0.6, 0.0, 0.0)
    glBegin(GL_QUADS)
    glVertex2f(x - 28, y - 4)
    glVertex2f(x + 28, y - 4)
    glVertex2f(x + 28, y + 2)
    glVertex2f(x - 28, y + 2)
    glEnd()

    # ৫. হেডলাইট (Yellow Headlights)
    glColor3f(1.0, 1.0, 0.0)
    glBegin(GL_QUADS)
    glVertex2f(x - 18, y + 62); glVertex2f(x - 10, y + 62); glVertex2f(x - 10, y + 65); glVertex2f(x - 18, y + 65)
    glVertex2f(x + 10, y + 62); glVertex2f(x + 18, y + 62); glVertex2f(x + 18, y + 65); glVertex2f(x + 10, y + 65)
    glEnd()

def draw_scene():
    global road_offset, score, game_state, enemy_speed
    
    # ব্যাকগ্রাউন্ড গ্রাস (Green Grass)
    glColor3f(0.1, 0.5, 0.1)
    glBegin(GL_QUADS)
    glVertex2f(0, 0); glVertex2f(WIDTH, 0); glVertex2f(WIDTH, HEIGHT); glVertex2f(0, HEIGHT)
    glEnd()

    # মেইন রেসিং ট্র্যাক (Grey Road)
    glColor3f(0.2, 0.2, 0.2)
    glBegin(GL_QUADS)
    glVertex2f(180, 0); glVertex2f(420, 0); glVertex2f(420, HEIGHT); glVertex2f(180, HEIGHT)
    glEnd()

    # রাস্তার দুই পাশের সাদা বর্ডার লাইন
    glColor3f(1.0, 1.0, 1.0)
    glLineWidth(3.0)
    glBegin(GL_LINES)
    glVertex2f(190, 0); glVertex2f(190, HEIGHT)
    glVertex2f(410, 0); glVertex2f(410, HEIGHT)
    glEnd()

    # ডাইনামিক স্ক্রোলিং ডিভাইডার লাইন (Moving Road Effect)
    glEnable(GL_LINE_STIPPLE)
    glLineStipple(2, 0x00FF) 
    glLineWidth(4.0)
    glBegin(GL_LINES)
    glVertex2f(300, 0 + road_offset)
    glVertex2f(300, HEIGHT + road_offset)
    glEnd()
    glDisable(GL_LINE_STIPPLE)

    # বেজিয়ার কার্ভ দিয়ে তৈরি নদী ড্র করা
    draw_scenic_bezier_rail()

    # গেমের স্টেট অনুযায়ী আলাদা স্ক্রিন রেন্ডার করা
    if game_state == 'MENU':
        # নতুন যুক্ত হওয়া স্টার্ট মেনু প্যানেল
        glColor4f(0.0, 0.0, 0.0, 0.85)
        glBegin(GL_QUADS)
        glVertex2f(100, 150); glVertex2f(500, 150); glVertex2f(500, 550); glVertex2f(100, 550)
        glEnd()
        
        draw_ui_text("2D RACING ENGINE", 210, 470, 1.0, 1.0, 0.0)
        draw_ui_text("---------------------", 215, 440, 0.5, 0.5, 0.5)
        draw_ui_text("Press 'S' to START GAME", 190, 360, 0.0, 1.0, 0.0)
        draw_ui_text("Controls: W/S/A/D or Arrows", 185, 280, 0.8, 0.8, 0.8)
        draw_ui_text("Press 'ESC' to Exit", 225, 220, 0.7, 0.7, 0.7)

    elif game_state == 'PLAYING':
        # ইন-গেম ড্যাশবোর্ড বা HUD
        draw_ui_text(f"SCORE: {score}", 20, HEIGHT - 40, 1.0, 1.0, 0.0)
        draw_ui_text(f"SPEED: {int(enemy_speed * 22)} KM/H", 20, HEIGHT - 70, 0.2, 1.0, 0.2)
        
        draw_professional_car(player_x, player_y, is_player=True)
        draw_professional_car(enemy_x, enemy_y, is_player=False)

    elif game_state == 'GAMEOVER':
        # প্রফেশনাল গেম ওভার প্যানেল
        glColor4f(0.0, 0.0, 0.0, 0.75)
        glBegin(GL_QUADS)
        glVertex2f(150, 200); glVertex2f(450, 200); glVertex2f(450, 500); glVertex2f(150, 500)
        glEnd()
        
        draw_ui_text("GAME OVER", 245, 420, 1.0, 0.1, 0.1)
        draw_ui_text(f"Final Score: {score}", 245, 370, 1.0, 1.0, 1.0)
        draw_ui_text("Press 'R' to Restart", 225, 320, 0.0, 1.0, 0.0)
        draw_ui_text("Press 'M' for Main Menu", 210, 270, 0.0, 0.8, 1.0)

# কী করছে: কিবোর্ডের নরমাল কি রিড করে মেনু নেভিগেশন ও গাড়ির মুভমেন্ট কন্ট্রোল করছে
def keyboard_input(key, x, y):
    global player_x, player_y, game_state
    
    # ESC Key দিয়ে এক্সিট
    if key == b'\x1b': 
        glutDestroyWindow(wind)
        sys.exit(0)
        
    # মেনু স্ক্রিনে 'S' চাপলে গেম স্টার্ট হবে
    if game_state == 'MENU' and (key == b's' or key == b'S'):
        play_sound('menu_select')
        game_state = 'PLAYING'
        return
        
    # গেম ওভার স্ক্রিনে 'R' চাপলে রিস্টার্ট হবে
    if game_state == 'GAMEOVER' and (key == b'r' or key == b'R'):
        play_sound('menu_select')
        reset_game()
        game_state = 'PLAYING'
        return

    # গেম ওভার স্ক্রিন থেকে 'M' চাপলে মেইন মেনুতে ফিরে যাবে
    if game_state == 'GAMEOVER' and (key == b'm' or key == b'M'):
        play_sound('menu_select')
        reset_game()
        game_state = 'MENU'
        return

    if game_state != 'PLAYING': return
    
    # 8-Way Movement Configuration
    if (key == b'w' or key == b'W') and player_y < HEIGHT - 100:
        player_y += player_speed 
    elif (key == b's' or key == b'S') and player_y > 20:
        player_y -= player_speed 
    elif (key == b'a' or key == b'A') and player_x > 215:
        player_x -= player_speed 
    elif (key == b'd' or key == b'D') and player_x < 385:
        player_x += player_speed 
    glutPostRedisplay()

# কী করছে: কিবোর্ডের স্পেশাল ডিরেকশনাল অ্যারো কি হ্যান্ডেল করছে
def special_input(key, x, y):
    global player_x, player_y, game_state
    if game_state != 'PLAYING': return
    
    if key == GLUT_KEY_UP and player_y < HEIGHT - 100:
        player_y += player_speed
    elif key == GLUT_KEY_DOWN and player_y > 20:
        player_y -= player_speed
    elif key == GLUT_KEY_LEFT and player_x > 215:
        player_x -= player_speed
    elif key == GLUT_KEY_RIGHT and player_x < 385:
        player_x += player_speed
    glutPostRedisplay()

def update_game_loop(value):
    global enemy_y, enemy_x, enemy_speed, score, game_state, road_offset
    
    if game_state == 'PLAYING':
        enemy_y -= enemy_speed # শত্রু গাড়ি নিচে নামছে
        
        # রাস্তা স্ক্রোলিং অ্যানিমেশন
        road_offset -= enemy_speed
        if road_offset < -HEIGHT:
            road_offset = 0
            
        # শত্রু গাড়ি স্ক্রিন পার হলে স্কোর বাড়বে এবং সাউন্ড প্লে হবে
        if enemy_y < -70:
            enemy_y = HEIGHT
            enemy_x = random.randint(220, 380)
            score += 1
            play_sound('score') # স্কোর বাড়ার সাউন্ড ইফেক্ট
            if score % 2 == 0: 
                enemy_speed += 0.8

        # Accurate Axis-Aligned Bounding Box (AABB) Collision System
        if (abs(player_x - enemy_x) < 38) and (abs(player_y - enemy_y) < 60):
            play_sound('crash') # ক্র্যাশ হওয়ার সাউন্ড ইফেক্ট
            game_state = 'GAMEOVER'

    glutPostRedisplay()
    glutTimerFunc(16, update_game_loop, 0) # Smooth 60 FPS Loop

def reset_game():
    global player_x, player_y, enemy_x, enemy_y, enemy_speed, score, road_offset
    player_x = 300
    player_y = 100
    enemy_x = random.randint(220, 380)
    enemy_y = 700
    enemy_speed = 5
    score = 0
    road_offset = 0

def iterate():
    glViewport(0, 0, WIDTH, HEIGHT)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0.0, WIDTH, 0.0, HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    iterate()
    draw_scene()
    glutSwapBuffers()

# গ্লুট ইনিশিয়ালাইজেশন
glutInit()
glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE)
glutInitWindowSize(WIDTH, HEIGHT)
wind = glutCreateWindow(b"Track C: Professional 2D Racing Engine with Audio")
glutDisplayFunc(showScreen)
glutKeyboardFunc(keyboard_input) 
glutSpecialFunc(special_input)   
glutTimerFunc(16, update_game_loop, 0) 
glutMainLoop()