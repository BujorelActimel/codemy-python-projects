import os
import pgzrun
import random
import pygame

WIDTH, HEIGHT = 600, 600

os.environ['SDL_VIDEO_WINDOW_POS'] = 'center'

fruits = ['apple', 'orange', 'pineapple']
current_fruit = Actor(random.choice(fruits))
missed = False

def place_fruit():
    global current_fruit, missed
    fruit_name = random.choice(fruits)
    current_fruit = Actor(fruit_name)
    current_fruit.x = random.randint(50, 550)
    current_fruit.y = random.randint(50, 550)
    missed = False

def on_mouse_down(pos):
    global missed
    if missed:
        return
    sounds.gun_shot.play()
    if current_fruit.collidepoint(pos):
        print("Good shot!")
        place_fruit()
    else:
        missed = True
        # quit()

def draw():
    screen.clear()
    screen.fill((145, 145, 250))
    current_fruit.draw()
    if missed:
        screen.draw.text("You missed!", (250, 300))


place_fruit()

pgzrun.go()
