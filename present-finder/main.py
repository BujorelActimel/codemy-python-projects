import pygame
import random
import math
import sounddevice as sd
import soundfile as sf
import numpy as np
import threading
from queue import Queue

# Initialize Pygame (without mixer)
pygame.init()

# Set up display
WIDTH = 800
HEIGHT = 600
window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Christmas Present Catcher")

# Colors
WHITE = (255, 255, 255)
RED = (255, 50, 50)
DARK_RED = (200, 0, 0)
GREEN = (34, 139, 34)
BLACK = (30, 30, 30)
BLUE = (25, 25, 112)
GOLD = (255, 215, 0)
SNOW_BLUE = (235, 245, 255)
SILVER = (192, 192, 192)

# Load and scale background
bg = pygame.Surface((WIDTH, HEIGHT))
for i in range(HEIGHT):
    # Create gradient from dark blue to lighter blue
    color = [(25 + (i/HEIGHT)*30), (25 + (i/HEIGHT)*40), (112 + (i/HEIGHT)*40)]
    pygame.draw.line(bg, color, (0, i), (WIDTH, i))

# Audio setup
class AudioPlayer:
    def __init__(self, filename):
        self.data, self.samplerate = sf.read(filename)
        if len(self.data.shape) > 1:
            self.data = self.data[:, 0]  # Convert to mono if stereo
        self.playing = False
        self.speed = 1.0
        self.position = 0
        self.stream = None
        self.audio_queue = Queue()
        
    def audio_callback(self, outdata, frames, time, status):
        if status:
            print(status)
        
        # Calculate how many samples to read based on current speed
        samples_to_read = int(frames * self.speed)
        
        # Get the required audio samples
        if self.position + samples_to_read > len(self.data):
            # Loop back to start
            first_part = self.data[self.position:]
            remaining = samples_to_read - len(first_part)
            second_part = self.data[:remaining]
            chunk = np.concatenate((first_part, second_part))
            self.position = remaining
        else:
            chunk = self.data[self.position:self.position + samples_to_read]
            self.position += samples_to_read
        
        # Resample to match original frame size
        chunk = np.interp(
            np.linspace(0, len(chunk), frames),
            np.arange(len(chunk)),
            chunk
        )
        
        outdata[:, 0] = chunk

    def play(self):
        if not self.playing:
            self.stream = sd.OutputStream(
                channels=1,
                samplerate=self.samplerate,
                callback=self.audio_callback
            )
            self.stream.start()
            self.playing = True

    def stop(self):
        if self.playing:
            self.stream.stop()
            self.stream.close()
            self.playing = False

    def set_speed(self, speed):
        self.speed = speed

# Create audio player
try:
    audio_player = AudioPlayer('sounds/jingle-bells.wav')
    audio_player.play()
except Exception as e:
    print(f"Couldn't load audio file! Error: {e}")
    audio_player = None

class Snowflake:
    def __init__(self):
        self.reset()
        self.y = random.randint(0, HEIGHT)
        
    def reset(self):
        self.x = random.randint(0, WIDTH)
        self.y = -10
        self.speed = random.uniform(2, 5)
        self.size = random.uniform(1, 3)
        self.wobble = random.uniform(-1, 1)
        self.wobble_speed = random.uniform(0.1, 0.2)
        self.angle = 0
        
    def move(self):
        self.y += self.speed
        self.angle += self.wobble_speed
        self.x += math.sin(self.angle) * self.wobble
        
        if self.y > HEIGHT:
            self.reset()

# Create snowflakes
snowflakes = [Snowflake() for _ in range(100)]

class ParticleEffect:
    def __init__(self, x, y, color, is_collect=True):
        self.particles = []
        num_particles = 20 if is_collect else 10
        for _ in range(num_particles):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2, 6)
            self.particles.append({
                'x': x,
                'y': y,
                'dx': math.cos(angle) * speed,
                'dy': math.sin(angle) * speed,
                'life': 1.0,
                'color': color,
                'size': random.uniform(2, 4)
            })
            
    def update(self):
        for p in self.particles[:]:
            p['x'] += p['dx']
            p['y'] += p['dy']
            p['dy'] += 0.1  # Gravity
            p['life'] -= 0.02
            if p['life'] <= 0:
                self.particles.remove(p)
                
    def draw(self, surface):
        for p in self.particles:
            alpha = int(p['life'] * 255)
            color = p['color'] + (alpha,)
            surf = pygame.Surface((p['size'] * 2, p['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, color, (p['size'], p['size']), p['size'])
            surface.blit(surf, (p['x'] - p['size'], p['y'] - p['size']))

class FallingObject:
    def __init__(self, is_coal=False, base_speed=4):
        self.width = 30 if is_coal else 40
        self.height = 30 if is_coal else 40
        self.x = random.randint(0, WIDTH - self.width)
        self.y = -self.height
        self.is_coal = is_coal
        self.base_speed = base_speed
        self.speed = base_speed + random.uniform(-0.5, 0.5)
        self.color = BLACK if is_coal else random.choice([RED, GREEN, GOLD])
        self.wobble = random.uniform(-1, 1)
        self.angle = 0

    def move(self):
        self.y += self.speed
        self.angle += 0.02
        self.x += math.sin(self.angle) * self.wobble

# Santa
santa_width = 80
santa_height = 80
santa_x = WIDTH // 2 - santa_width // 2
santa_y = HEIGHT - santa_height - 10
santa_speed = 8

# Game variables
score = 0
lives = 3
game_over = False
base_speed = 4
falling_objects = []
spawn_timer = 0
spawn_delay = 60
clock = pygame.time.Clock()
time_elapsed = 0
particle_effects = []

# Create initial objects
falling_objects = [
    FallingObject(is_coal=False, base_speed=base_speed),
    FallingObject(is_coal=True, base_speed=base_speed)
]

def draw_santa(x, y):
    # Body shadow
    pygame.draw.rect(window, DARK_RED, (x + 4, y + 24, santa_width, santa_height - 20))
    
    # Main body
    pygame.draw.rect(window, RED, (x, y + 20, santa_width, santa_height - 20))
    
    # Belt
    pygame.draw.rect(window, BLACK, (x, y + 50, santa_width, 10))
    pygame.draw.rect(window, GOLD, (x + santa_width//2 - 5, y + 50, 15, 10))
    
    # Hat shadow
    pygame.draw.polygon(window, DARK_RED, [
        (x + santa_width//2 + 4, y + 4),
        (x + 14, y + 34),
        (x + santa_width - 6, y + 34)
    ])
    
    # Hat
    pygame.draw.polygon(window, RED, [
        (x + santa_width//2, y),
        (x + 10, y + 30),
        (x + santa_width - 10, y + 30)
    ])
    
    # Hat trim
    pygame.draw.rect(window, WHITE, (x + 8, y + 25, santa_width - 16, 8))
    
    # Pom-pom shadow
    pygame.draw.circle(window, SILVER, (x + santa_width//2 + 2, y + 2), 10)
    # Pom-pom
    pygame.draw.circle(window, WHITE, (x + santa_width//2, y), 10)

def draw_object(obj):
    if obj.is_coal:
        # Coal shadow
        shadow_points = [(x + 4, y + 4) for x, y in [
            (obj.x, obj.y + obj.height//2),
            (obj.x + obj.width//3, obj.y),
            (obj.x + 2*obj.width//3, obj.y + obj.height//3),
            (obj.x + obj.width, obj.y + obj.height//2),
            (obj.x + 2*obj.width//3, obj.y + obj.height),
            (obj.x + obj.width//3, obj.y + 2*obj.height//3)
        ]]
        pygame.draw.polygon(window, (20, 20, 20), shadow_points)
        
        # Main coal
        points = [
            (obj.x, obj.y + obj.height//2),
            (obj.x + obj.width//3, obj.y),
            (obj.x + 2*obj.width//3, obj.y + obj.height//3),
            (obj.x + obj.width, obj.y + obj.height//2),
            (obj.x + 2*obj.width//3, obj.y + obj.height),
            (obj.x + obj.width//3, obj.y + 2*obj.height//3)
        ]
        pygame.draw.polygon(window, BLACK, points)
        pygame.draw.circle(window, (60, 60, 60), 
                         (obj.x + obj.width//3, obj.y + obj.height//3), 2)
    else:
        # Present shadow
        pygame.draw.rect(window, (obj.color[0]//2, obj.color[1]//2, obj.color[2]//2),
                        (obj.x + 4, obj.y + 4, obj.width, obj.height))
        
        # Present box
        pygame.draw.rect(window, obj.color, (obj.x, obj.y, obj.width, obj.height))
        
        # Ribbon
        ribbon_color = GOLD if obj.color == RED else RED
        pygame.draw.rect(window, ribbon_color,
                        (obj.x + obj.width//2 - 2, obj.y, 4, obj.height))
        pygame.draw.rect(window, ribbon_color,
                        (obj.x, obj.y + obj.height//2 - 2, obj.width, 4))
        pygame.draw.circle(window, ribbon_color,
                         (obj.x + obj.width//2, obj.y + obj.height//2), 6)

# Game loop
running = True
while running:
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and game_over:
            if event.key == pygame.K_SPACE:
                # Reset game
                score = 0
                lives = 3
                game_over = False
                base_speed = 4
                time_elapsed = 0
                if audio_player:
                    audio_player.set_speed(1.0)  # Reset speed but don't restart
                falling_objects = [
                    FallingObject(is_coal=False, base_speed=base_speed),
                    FallingObject(is_coal=True, base_speed=base_speed)
                ]
                particle_effects = []

    if not game_over:
        time_elapsed += 1
        
        if time_elapsed % 600 == 0:  # Every 10 seconds
            base_speed += 0.5

        # Move Santa
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and santa_x > 0:
            santa_x -= santa_speed
        if keys[pygame.K_RIGHT] and santa_x < WIDTH - santa_width:
            santa_x += santa_speed

        # Update snowflakes
        for snowflake in snowflakes:
            snowflake.move()

        # Spawn new objects
        spawn_timer += 1
        if spawn_timer >= spawn_delay:
            spawn_timer = 0
            is_coal = random.random() < (0.2 + min(0.3, score * 0.01))
            falling_objects.append(FallingObject(is_coal=is_coal, base_speed=base_speed))

        # Update objects
        for obj in falling_objects[:]:
            obj.move()
            
            # Check collision with Santa
            if (santa_x < obj.x + obj.width and
                santa_x + santa_width > obj.x and
                santa_y < obj.y + obj.height and
                santa_y + santa_height > obj.y):
                if obj.is_coal:
                    lives -= 1
                    particle_effects.append(ParticleEffect(obj.x + obj.width//2,
                                                        obj.y + obj.height//2,
                                                        BLACK, False))
                    if lives <= 0:
                        game_over = True
                else:
                    score += 1
                    particle_effects.append(ParticleEffect(obj.x + obj.width//2,
                                                        obj.y + obj.height//2,
                                                        obj.color, True))
                falling_objects.remove(obj)
                continue
            
            # Remove if past bottom
            if obj.y > HEIGHT:
                if not obj.is_coal:
                    lives -= 1
                    if lives <= 0:
                        game_over = True
                falling_objects.remove(obj)

        # Update particle effects
        for effect in particle_effects[:]:
            effect.update()
            if not effect.particles:
                particle_effects.remove(effect)

    # Draw everything
    window.blit(bg, (0, 0))
    
    # Draw snowflakes
    for snowflake in snowflakes:
        pygame.draw.circle(window, WHITE, 
                         (int(snowflake.x), int(snowflake.y)), 
                         int(snowflake.size))
    
    # Draw objects
    for obj in falling_objects:
        draw_object(obj)
    
    # Draw particle effects
    for effect in particle_effects:
        effect.draw(window)
    
    # Draw Santa
    draw_santa(santa_x, santa_y)

    # Draw UI
    font = pygame.font.Font(None, 36)
    score_text = font.render(f'Score: {score}', True, WHITE)
    lives_text = font.render(f'Lives: {lives}', True, WHITE)
    speed_text = font.render(f'Speed: {base_speed:.1f}', True, WHITE)
    window.blit(score_text, (10, 10))
    window.blit(lives_text, (WIDTH - 100, 10))
    window.blit(speed_text, (WIDTH//2 - 50, 10))

    # Draw game over
    if game_over:
        # Overlay
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(128)
        window.blit(overlay, (0, 0))
        
        # Game over text
        font = pygame.font.Font(None, 74)
        game_over_text = font.render('Game Over!', True, WHITE)
        restart_text = font.render('Press SPACE to restart', True, WHITE)
        final_score = font.render(f'Final Score: {score}', True, WHITE)
        
        window.blit(game_over_text, (WIDTH//2 - game_over_text.get_width()//2, HEIGHT//2 - 80))
        window.blit(final_score, (WIDTH//2 - final_score.get_width()//2, HEIGHT//2))
        window.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 80))

    pygame.display.flip()
    clock.tick(60)

# Clean up
if audio_player:
    audio_player.stop()
pygame.quit()
