from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import sys
import math

WIDTH, HEIGHT = 600, 700

# Game States & Positions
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
game_over = False
wind = None

# Bezier Curve Control Points for Decorative Winding Side Railing
bezier_pts = [[80, 0], [20, 200], [120, 400], [50, 700]]

# কী করছে: গেমের যাবতীয় টেক্সট UI (Score, Speed, Game Over) স্ক্রিনে রেন্ডার করছে
# কেন লাগছে: প্লেয়ারকে লাইভ গেমের তথ্য এবং গেম ওভার হলে রিস্টার্ট/এক্সিট অপশন দেখানোর জন্য
# real world-এ এটা কোথায় দেখা যায়: যেকোনো প্রফেশনাল গেমের HUD (Heads-Up Display) বা মেইন মেনুতে [cite: 6]
def draw_ui_text(text, x, y, r=1.0, g=1.0, b=1.0):
    glColor3f(r, g, b)
    glRasterPos2f(x, y)
    for char in text:
        glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(char))

# কী করছে: ৪টি কন্ট্রোল পয়েন্ট ব্যবহার করে গাণিতিক সূত্রের মাধ্যমে একটি মসৃণ বাঁকানো সাইড-রেইলিং বা নদী আঁকছে
# কেন লাগছে: প্রোজেক্টে বেজিয়ার কার্ভের রিকোয়ারমেন্ট পূরণ করা এবং সাইড সিনারিকে সুন্দর করার জন্য
# real world-এ এটা কোথায় দেখা যায়: গেমের ম্যাপ ডিজাইন, কোস্টলাইন জেনারেশন অথবা ভেক্টর গ্রাফিক্স সফটওয়্যারে 
def draw_scenic_bezier_rail():
    glColor3f(0.0, 0.8, 0.8) # সায়ান কালার রেলিং/নদী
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

# কী করছে: জ্যামিতিক শেপ জোড়া দিয়ে হেডলাইট, স্পয়লার ও চাকা সহ একটি প্রফেশনাল স্পোর্টস কার আঁকছে
# কেন লাগছে: গেমের ভিজ্যুয়াল কোয়ালিটি অনেক বেশি আকর্ষণীয় ও রিয়ালিস্টিক করার জন্য
# real world-এ এটা কোথায় দেখা যায়: ২D আর্কেড রেসিং গেমের স্প্রাইট ও কার মডেলিং ডিজাইনে [cite: 15]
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
    global road_offset, score, game_over, enemy_speed
    
    # ব্যাকগ্রাউন্ড গ্রাস (Green Grass)
    glColor3f(0.1, 0.5, 0.1)
    glBegin(GL_QUADS)
    glVertex2f(0, 0); glVertex2f(WIDTH, 0); glVertex2f(WIDTH, HEIGHT); glVertex2f(0, HEIGHT)
    glEnd()

    # মেন রেসিং ট্র্যাক (Grey Road)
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

    # বেজিয়ার কার্ভ দিয়ে তৈরি রেলিং ড্র করা
    draw_scenic_bezier_rail()

    # UI ও ইন গেম ড্যাশবোর্ড
    draw_ui_text(f"SCORE: {score}", 20, HEIGHT - 40, 1.0, 1.0, 0.0)
    draw_ui_text(f"SPEED: {int(enemy_speed * 22)} KM/H", 20, HEIGHT - 70, 0.2, 1.0, 0.2)
    draw_ui_text("Controls: W/S/A/D or Arrows", 20, HEIGHT - 100, 0.8, 0.8, 0.8)

    if not game_over:
        draw_professional_car(player_x, player_y, is_player=True)
        draw_professional_car(enemy_x, enemy_y, is_player=False)
    else:
        # প্রফেশনাল গেম ওভার প্যানেল
        glColor4f(0.0, 0.0, 0.0, 0.7)
        glBegin(GL_QUADS)
        glVertex2f(150, 200); glVertex2f(450, 200); glVertex2f(450, 500); glVertex2f(150, 500)
        glEnd()
        
        draw_ui_text("GAME OVER", 240, 420, 1.0, 0.1, 0.1)
        draw_ui_text(f"Final Score: {score}", 240, 370, 1.0, 1.0, 1.0)
        draw_ui_text("Press 'R' to Restart", 220, 320, 0.0, 1.0, 0.0)
        draw_ui_text("Press 'ESC' to Exit", 225, 270, 0.7, 0.7, 0.7)

# কী করছে: কিবোর্ডের নরমাল কি (W, A, S, D, R, ESC) রিড করে গাড়ির ৮-মুখী মুভমেন্ট ও স্টেট কন্ট্রোল করছে
# কেন লাগছে: গেমারদের স্ট্যান্ডার্ড কিবোর্ড কন্ট্রোল এক্সপেরিয়েন্স এবং গেম রিস্টার্টের সুবিধা দেওয়ার জন্য
# real world-এ এটা কোথায় দেখা যায়: পিসি বা ওয়েবের যেকোনো স্ট্যান্ডার্ড ড্রাইভিং/অ্যাকশন গেমের কন্ট্রোলারে [cite: 15]
def keyboard_input(key, x, y):
    global player_x, player_y, game_over
    if key == b'\x1b': # ESC Key
        glutDestroyWindow(wind)
        sys.exit(0)
    elif (key == b'r' or key == b'R') and game_over:
        reset_game()
        return

    if game_over: return
    # 8-Way Movement Configuration
    if (key == b'w' or key == b'W') and player_y < HEIGHT - 100:
        player_y += player_speed # সামনে এগিয়ে যাওয়া (Up translation)
    elif (key == b's' or key == b'S') and player_y > 20:
        player_y -= player_speed # পেছনে ব্যাক করা (Down translation)
    elif (key == b'a' or key == b'A') and player_x > 215:
        player_x -= player_speed # বামে যাওয়া
    elif (key == b'd' or key == b'D') and player_x < 385:
        player_x += player_speed # ডানে যাওয়া
    glutPostRedisplay()

# কী করছে: কিবোর্ডের স্পেশাল ডিরেকশনাল অ্যারো কি (Up, Down, Left, Right) হ্যান্ডেল করছে
# কেন লাগছে: প্লেয়ার যেন W/A/S/D এর পাশাপাশি অ্যারো কি দিয়েও গাড়ি সবদিকে সরাতে পারে
# real world-এ এটা কোথায় দেখা যায়: মাল্টি-কন্ট্রোল গ্রাফিক্স অ্যাপ্লিকেশন বা গেম ইঞ্জিনে [cite: 15]
def special_input(key, x, y):
    global player_x, player_y, game_over
    if game_over: return
    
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
    global enemy_y, enemy_x, enemy_speed, score, game_over, road_offset
    
    if not game_over:
        enemy_y -= enemy_speed # শত্রু গাড়ি নিচে নামছে
        
        # রাস্তা স্ক্রোলিং অ্যানিমেশন
        road_offset -= enemy_speed
        if road_offset < -HEIGHT:
            road_offset = 0
            
        # শত্রু গাড়ি স্ক্রিন পার হলে আবার নতুন গাড়ি আসা
        if enemy_y < -70:
            enemy_y = HEIGHT
            enemy_x = random.randint(220, 380)
            score += 1
            if score % 2 == 0: # প্রতি ২ স্কোরে গেমের স্পিড বাড়বে
                enemy_speed += 0.8

        # Accurate Axis-Aligned Bounding Box (AABB) Collision System
        if (abs(player_x - enemy_x) < 38) and (abs(player_y - enemy_y) < 60):
            game_over = True

        glutPostRedisplay()
        glutTimerFunc(16, update_game_loop, 0) # Smooth 60 FPS Loop

def reset_game():
    global player_x, player_y, enemy_x, enemy_y, enemy_speed, score, game_over, road_offset
    player_x = 300
    player_y = 100
    enemy_x = random.randint(220, 380)
    enemy_y = 700
    enemy_speed = 5
    score = 0
    road_offset = 0
    game_over = False
    glutTimerFunc(16, update_game_loop, 0)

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
wind = glutCreateWindow(b"Track C: Professional 2D Racing Engine")
glutDisplayFunc(showScreen)
glutKeyboardFunc(keyboard_input) # W, A, S, D, ESC, R লিসেনার
glutSpecialFunc(special_input)   # অ্যারো কি লিসেনার
glutTimerFunc(16, update_game_loop, 0) 
glutMainLoop()