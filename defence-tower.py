import pygame
import math
import random
import sys

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Castle Defender - Tower Defense Game")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
LIGHT_BLUE = (173, 216, 230)
DARK_GREEN = (0, 100, 0)
CYAN = (0, 255, 255)
PINK = (255, 192, 203)
DARK_RED = (139, 0, 0)

# Game variables
clock = pygame.time.Clock()
FPS = 60
font = pygame.font.SysFont(None, 36)
small_font = pygame.font.SysFont(None, 24)
tiny_font = pygame.font.SysFont(None, 20)

# Game state
game_state = "playing"  # playing, game_over, victory, paused
wave = 1
coins = 100
score = 0
lives = 20
difficulty = "normal"  # easy, normal, hard
paused = False

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.size = random.randint(2, 5)
        self.speed_x = random.uniform(-3, 3)
        self.speed_y = random.uniform(-3, 3)
        self.life = 30
        
    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.life -= 1
        self.size = max(0, self.size - 0.1)
        
    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), int(self.size))
        
    def is_dead(self):
        return self.life <= 0

class Castle:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.health = 1000
        self.max_health = 1000
        
    def draw(self, screen):
        # Draw castle base
        pygame.draw.rect(screen, GRAY, (self.x, self.y, self.width, self.height))
        # Draw castle towers
        pygame.draw.rect(screen, DARK_GREEN, (self.x - 10, self.y - 30, 20, 30))
        pygame.draw.rect(screen, DARK_GREEN, (self.x + self.width - 10, self.y - 30, 20, 30))
        # Draw castle flag
        pygame.draw.rect(screen, RED, (self.x + self.width//2 - 2, self.y - 60, 4, 30))
        pygame.draw.polygon(screen, RED, [(self.x + self.width//2 - 2, self.y - 60),
                                          (self.x + self.width//2 + 15, self.y - 50),
                                          (self.x + self.width//2 - 2, self.y - 40)])
        # Draw health bar
        pygame.draw.rect(screen, RED, (self.x, self.y - 100, self.width, 15))
        pygame.draw.rect(screen, GREEN, (self.x, self.y - 100, self.width * (self.health / self.max_health), 15))
        # Draw health text
        health_text = tiny_font.render(f"{self.health}/{self.max_health}", True, BLACK)
        screen.blit(health_text, (self.x + self.width//2 - health_text.get_width()//2, self.y - 100))

class Enemy:
    def __init__(self, x, y, enemy_type):
        self.x = x
        self.y = y
        self.type = enemy_type
        self.width = 30
        self.height = 30
        self.speed = 1
        self.health = 100
        self.max_health = 100
        self.reward = 10
        self.path_index = 0
        self.flash_duration = 0
        
        # Set properties based on enemy type
        if enemy_type == "basic":
            self.speed = 1
            self.health = 50
            self.max_health = 50
            self.reward = 5
            self.color = RED
        elif enemy_type == "fast":
            self.speed = 2
            self.health = 30
            self.max_health = 30
            self.reward = 10
            self.color = BLUE
        elif enemy_type == "tank":
            self.speed = 0.5
            self.health = 200
            self.max_health = 200
            self.reward = 20
            self.color = BROWN
        elif enemy_type == "boss":
            self.speed = 0.7
            self.health = 500
            self.max_health = 500
            self.reward = 100
            self.color = DARK_RED
            self.width = 50
            self.height = 50
            
    def draw(self, screen):
        # Draw enemy with flash effect when hit
        if self.flash_duration > 0:
            pygame.draw.rect(screen, WHITE, (self.x, self.y, self.width, self.height))
            self.flash_duration -= 1
        else:
            pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
            
        # Draw health bar
        pygame.draw.rect(screen, RED, (self.x, self.y - 10, self.width, 5))
        pygame.draw.rect(screen, GREEN, (self.x, self.y - 10, self.width * (self.health / self.max_health), 5))
        
    def move(self, path):
        if self.path_index < len(path) - 1:
            target_x, target_y = path[self.path_index + 1]
            dx = target_x - self.x
            dy = target_y - self.y
            distance = math.sqrt(dx**2 + dy**2)
            
            if distance < self.speed:
                self.path_index += 1
            else:
                self.x += (dx / distance) * self.speed
                self.y += (dy / distance) * self.speed
                
    def is_dead(self):
        return self.health <= 0
        
    def reached_castle(self):
        return self.path_index >= len(path) - 1
        
    def take_damage(self, damage):
        self.health -= damage
        self.flash_duration = 5
        return self.health <= 0

class Tower:
    def __init__(self, x, y, tower_type):
        self.x = x
        self.y = y
        self.width = 40
        self.height = 40
        self.type = tower_type
        self.range = 100
        self.damage = 20
        self.fire_rate = 30  # frames between shots
        self.fire_cooldown = 0
        self.target = None
        self.level = 1
        self.upgrade_cost = 50
        self.sell_value = 0
        
        # Set properties based on tower type
        if tower_type == "basic":
            self.color = YELLOW
            self.damage = 20
            self.range = 100
            self.fire_rate = 30
            self.sell_value = 25
        elif tower_type == "sniper":
            self.color = PURPLE
            self.damage = 50
            self.range = 200
            self.fire_rate = 60
            self.sell_value = 50
        elif tower_type == "cannon":
            self.color = ORANGE
            self.damage = 30
            self.range = 80
            self.fire_rate = 45
            self.sell_value = 40
        elif tower_type == "ice":
            self.color = CYAN
            self.damage = 15
            self.range = 90
            self.fire_rate = 35
            self.sell_value = 60
            
    def draw(self, screen):
        # Draw tower
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        # Draw tower details based on type
        if self.type == "basic":
            pygame.draw.circle(screen, (200, 200, 0), (self.x + self.width//2, self.y + self.height//2), 10)
        elif self.type == "sniper":
            pygame.draw.rect(screen, (100, 0, 100), (self.x + 15, self.y + 10, 10, 20))
        elif self.type == "cannon":
            pygame.draw.circle(screen, (200, 100, 0), (self.x + self.width//2, self.y + self.height//2), 15)
        elif self.type == "ice":
            pygame.draw.circle(screen, (150, 200, 255), (self.x + self.width//2, self.y + self.height//2), 12)
            
        # Draw range circle when selected
        if selected_tower == self:
            pygame.draw.circle(screen, (100, 100, 100, 100), (self.x + self.width//2, self.y + self.height//2), self.range, 1)
        # Draw level indicator
        level_text = tiny_font.render(str(self.level), True, BLACK)
        screen.blit(level_text, (self.x + self.width//2 - 5, self.y + self.height//2 - 10))
        
    def find_target(self, enemies):
        if self.fire_cooldown > 0:
            self.fire_cooldown -= 1
            return None
            
        closest_enemy = None
        min_distance = self.range
        
        for enemy in enemies:
            dx = enemy.x + enemy.width//2 - (self.x + self.width//2)
            dy = enemy.y + enemy.height//2 - (self.y + self.height//2)
            distance = math.sqrt(dx**2 + dy**2)
            
            if distance < min_distance:
                min_distance = distance
                closest_enemy = enemy
                
        self.target = closest_enemy
        return closest_enemy
        
    def shoot(self, enemies, projectiles):
        target = self.find_target(enemies)
        if target and self.fire_cooldown <= 0:
            # Create projectile
            start_x = self.x + self.width//2
            start_y = self.y + self.height//2
            end_x = target.x + target.width//2
            end_y = target.y + target.height//2
            projectiles.append(Projectile(start_x, start_y, end_x, end_y, self.damage, self.type))
            self.fire_cooldown = self.fire_rate
            return True
        return False
        
    def upgrade(self):
        global coins
        if coins >= self.upgrade_cost:
            coins -= self.upgrade_cost
            self.level += 1
            self.damage += 10
            self.range += 10
            # Increase fire rate (decrease cooldown)
            self.fire_rate = max(10, self.fire_rate - 2)
            self.upgrade_cost = self.level * 50
            self.sell_value += 20
            return True
        return False
        
    def sell(self):
        global coins
        coins += self.sell_value
        return True

class Projectile:
    def __init__(self, x, y, target_x, target_y, damage, projectile_type):
        self.x = x
        self.y = y
        self.speed = 5
        self.damage = damage
        self.type = projectile_type
        self.target_x = target_x
        self.target_y = target_y
        self.particles = []
        
        # Calculate direction
        dx = target_x - x
        dy = target_y - y
        distance = math.sqrt(dx**2 + dy**2)
        self.dx = (dx / distance) * self.speed
        self.dy = (dy / distance) * self.speed
        
        # Set color and properties based on type
        if projectile_type == "basic":
            self.color = YELLOW
            self.size = 5
        elif projectile_type == "sniper":
            self.color = PURPLE
            self.size = 3
            self.speed = 8
        elif projectile_type == "cannon":
            self.color = ORANGE
            self.size = 8
        elif projectile_type == "ice":
            self.color = CYAN
            self.size = 6
            
    def move(self):
        self.x += self.dx
        self.y += self.dy
        
        # Create trail particles for some projectile types
        if self.type in ["sniper", "ice"] and random.random() < 0.3:
            self.particles.append(Particle(self.x, self.y, self.color))
            
        # Update particles
        for particle in self.particles[:]:
            particle.update()
            if particle.is_dead():
                self.particles.remove(particle)
        
    def draw(self, screen):
        # Draw particles
        for particle in self.particles:
            particle.draw(screen)
            
        # Draw projectile
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)
        
    def hit_target(self, enemies):
        for enemy in enemies:
            if (abs(self.x - (enemy.x + enemy.width//2)) < enemy.width//2 and
                abs(self.y - (enemy.y + enemy.height//2)) < enemy.height//2):
                enemy.take_damage(self.damage)
                return True
        return False
        
    def is_off_screen(self):
        return (self.x < -50 or self.x > SCREEN_WIDTH + 50 or
                self.y < -50 or self.y > SCREEN_HEIGHT + 50)

class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 15
        self.height = 15
        self.collected = False
        self.animation = 0
        
    def draw(self, screen):
        if not self.collected:
            self.animation = (self.animation + 0.2) % (2 * math.pi)
            # Pulsing effect
            size = 7 + math.sin(self.animation) * 2
            pygame.draw.circle(screen, YELLOW, (self.x + self.width//2, self.y + self.height//2), int(size))
            pygame.draw.circle(screen, (200, 200, 0), (self.x + self.width//2, self.y + self.height//2), int(size) - 2)
            
    def check_collection(self, castle):
        if not self.collected:
            # Simple distance check
            dx = self.x - (castle.x + castle.width//2)
            dy = self.y - (castle.y + castle.height//2)
            distance = math.sqrt(dx**2 + dy**2)
            
            if distance < 50:
                self.collected = True
                return True
        return False

# Game objects
castle = Castle(SCREEN_WIDTH//2 - 50, SCREEN_HEIGHT - 150, 100, 100)
enemies = []
towers = []
projectiles = []
coins_list = []
particles = []

# Path for enemies (simple path from top to castle)
path = [
    (0, 100),
    (200, 100),
    (200, 300),
    (600, 300),
    (600, 100),
    (SCREEN_WIDTH - 100, 100),
    (SCREEN_WIDTH - 100, 500),
    (SCREEN_WIDTH//2, 500),
    (SCREEN_WIDTH//2, SCREEN_HEIGHT - 150)
]

# UI buttons
tower_buttons = [
    {"rect": pygame.Rect(10, 10, 100, 50), "type": "basic", "cost": 50, "color": YELLOW, "desc": "Balanced tower"},
    {"rect": pygame.Rect(120, 10, 100, 50), "type": "sniper", "cost": 100, "color": PURPLE, "desc": "Long range, high damage"},
    {"rect": pygame.Rect(230, 10, 100, 50), "type": "cannon", "cost": 80, "color": ORANGE, "desc": "Area damage"},
    {"rect": pygame.Rect(340, 10, 100, 50), "type": "ice", "cost": 120, "color": CYAN, "desc": "Slows enemies"}
]

difficulty_buttons = [
    {"rect": pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 200, 140, 30), "text": "Easy", "difficulty": "easy"},
    {"rect": pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 165, 140, 30), "text": "Normal", "difficulty": "normal"},
    {"rect": pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 130, 140, 30), "text": "Hard", "difficulty": "hard"}
]

selected_tower_type = None
selected_tower = None
placing_tower = False
show_tooltip = None

# Wave management
wave_enemies = []
enemies_spawned = 0
enemies_to_spawn = 0
spawn_timer = 0
wave_delay = 180  # 3 seconds at 60 FPS
wave_in_progress = False

def start_wave():
    global wave_enemies, enemies_to_spawn, enemies_spawned, wave_in_progress
    wave_enemies = []
    enemies_spawned = 0
    enemies_to_spawn = 5 + wave * 2
    
    # Adjust enemy count based on difficulty
    if difficulty == "easy":
        enemies_to_spawn = max(3, int(enemies_to_spawn * 0.7))
    elif difficulty == "hard":
        enemies_to_spawn = int(enemies_to_spawn * 1.3)
    
    # Create enemy list for this wave
    for i in range(enemies_to_spawn):
        # Spawn different enemy types based on wave and difficulty
        if i % 15 == 0 and wave > 5:
            wave_enemies.append("boss")
        elif i % 10 == 0 and wave > 3:
            wave_enemies.append("tank")
        elif i % 5 == 0 and wave > 1:
            wave_enemies.append("fast")
        else:
            wave_enemies.append("basic")
            
    wave_in_progress = True

def spawn_enemy():
    global enemies_spawned
    if enemies_spawned < len(wave_enemies):
        enemy_type = wave_enemies[enemies_spawned]
        enemies.append(Enemy(path[0][0], path[0][1], enemy_type))
        enemies_spawned += 1

def draw_ui():
    # Draw coin count
    coin_text = font.render(f"Coins: {coins}", True, BLACK)
    screen.blit(coin_text, (SCREEN_WIDTH - 150, 10))
    
    # Draw wave info
    wave_text = font.render(f"Wave: {wave}", True, BLACK)
    screen.blit(wave_text, (SCREEN_WIDTH - 150, 50))
    
    # Draw lives
    lives_text = font.render(f"Lives: {lives}", True, BLACK)
    screen.blit(lives_text, (SCREEN_WIDTH - 150, 90))
    
    # Draw score
    score_text = font.render(f"Score: {score}", True, BLACK)
    screen.blit(score_text, (SCREEN_WIDTH - 150, 130))
    
    # Draw difficulty
    diff_text = small_font.render(f"Difficulty: {difficulty.capitalize()}", True, BLACK)
    screen.blit(diff_text, (SCREEN_WIDTH - 150, 170))
    
    # Draw tower buttons
    for button in tower_buttons:
        pygame.draw.rect(screen, button["color"], button["rect"])
        pygame.draw.rect(screen, BLACK, button["rect"], 2)
        cost_text = tiny_font.render(f"${button['cost']}", True, BLACK)
        screen.blit(cost_text, (button["rect"].x + 5, button["rect"].y + 5))
        type_text = tiny_font.render(button["type"], True, BLACK)
        screen.blit(type_text, (button["rect"].x + 5, button["rect"].y + 25))
        
    # Draw difficulty buttons
    for button in difficulty_buttons:
        color = GREEN if button["difficulty"] == difficulty else GRAY
        pygame.draw.rect(screen, color, button["rect"])
        pygame.draw.rect(screen, BLACK, button["rect"], 2)
        text = tiny_font.render(button["text"], True, BLACK)
        screen.blit(text, (button["rect"].x + 5, button["rect"].y + 5))
        
    # Draw upgrade/sell buttons if tower selected
    if selected_tower:
        # Upgrade button
        upgrade_rect = pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 100, 140, 40)
        pygame.draw.rect(screen, GREEN, upgrade_rect)
        pygame.draw.rect(screen, BLACK, upgrade_rect, 2)
        upgrade_text = tiny_font.render(f"Upgrade ${selected_tower.upgrade_cost}", True, BLACK)
        screen.blit(upgrade_text, (upgrade_rect.x + 5, upgrade_rect.y + 5))
        level_text = tiny_font.render(f"Level: {selected_tower.level}", True, BLACK)
        screen.blit(level_text, (upgrade_rect.x + 5, upgrade_rect.y + 20))
        
        # Sell button
        sell_rect = pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 50, 140, 40)
        pygame.draw.rect(screen, RED, sell_rect)
        pygame.draw.rect(screen, BLACK, sell_rect, 2)
        sell_text = tiny_font.render(f"Sell ${selected_tower.sell_value}", True, BLACK)
        screen.blit(sell_text, (sell_rect.x + 5, sell_rect.y + 15))
        
    # Draw pause button
    pause_rect = pygame.Rect(SCREEN_WIDTH - 50, SCREEN_HEIGHT - 50, 40, 40)
    pygame.draw.rect(screen, GRAY, pause_rect)
    pygame.draw.rect(screen, BLACK, pause_rect, 2)
    pause_text = tiny_font.render("||", True, BLACK)
    screen.blit(pause_text, (pause_rect.x + 15, pause_rect.y + 10))

def draw_path():
    # Draw path
    for i in range(len(path) - 1):
        start_pos = path[i]
        end_pos = path[i + 1]
        pygame.draw.line(screen, BROWN, start_pos, end_pos, 20)

def draw_game_over():
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(128)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))
    
    if game_state == "game_over":
        text = font.render("GAME OVER", True, RED)
    else:
        text = font.render("VICTORY!", True, GREEN)
        
    screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, SCREEN_HEIGHT//2 - 50))
    
    restart_text = font.render("Press R to Restart", True, WHITE)
    screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, SCREEN_HEIGHT//2 + 10))

def draw_pause_screen():
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(128)
    overlay.fill(BLACK)
    screen.blit(overlay, (0, 0))
    
    text = font.render("PAUSED", True, WHITE)
    screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, SCREEN_HEIGHT//2 - 50))
    
    resume_text = font.render("Press P to Resume", True, WHITE)
    screen.blit(resume_text, (SCREEN_WIDTH//2 - resume_text.get_width()//2, SCREEN_HEIGHT//2 + 10))

def restart_game():
    global wave, coins, score, lives, enemies, towers, projectiles, coins_list, particles
    global selected_tower, selected_tower_type, placing_tower, game_state, paused
    global wave_enemies, enemies_spawned, enemies_to_spawn, wave_in_progress
    
    wave = 1
    coins = 100
    score = 0
    lives = 20
    enemies = []
    towers = []
    projectiles = []
    coins_list = []
    particles = []
    selected_tower = None
    selected_tower_type = None
    placing_tower = False
    game_state = "playing"
    paused = False
    wave_enemies = []
    enemies_spawned = 0
    enemies_to_spawn = 0
    wave_in_progress = False
    castle.health = 1000

def create_explosion(x, y, color):
    for _ in range(20):
        particles.append(Particle(x, y, color))

# Main game loop
running = True
while running:
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_state != "playing":
                restart_game()
            if event.key == pygame.K_p and game_state == "playing":
                paused = not paused
                
        if event.type == pygame.MOUSEBUTTONDOWN and game_state == "playing" and not paused:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            
            # Check if clicking on tower buttons
            if not placing_tower:
                # Check tower buttons
                for button in tower_buttons:
                    if button["rect"].collidepoint(mouse_x, mouse_y):
                        if coins >= button["cost"]:
                            selected_tower_type = button["type"]
                            placing_tower = True
                            show_tooltip = None
                        break
                        
                # Check difficulty buttons
                for button in difficulty_buttons:
                    if button["rect"].collidepoint(mouse_x, mouse_y):
                        difficulty = button["difficulty"]
                        break
                        
                # Check pause button
                pause_rect = pygame.Rect(SCREEN_WIDTH - 50, SCREEN_HEIGHT - 50, 40, 40)
                if pause_rect.collidepoint(mouse_x, mouse_y):
                    paused = True
                    
                # Check if clicking on existing tower (for selection)
                selected_tower = None
                for tower in towers:
                    if (mouse_x > tower.x and mouse_x < tower.x + tower.width and
                        mouse_y > tower.y and mouse_y < tower.y + tower.height):
                        selected_tower = tower
                        break
                        
                # Check if clicking upgrade/sell buttons
                if selected_tower:
                    # Upgrade button
                    upgrade_rect = pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 100, 140, 40)
                    if upgrade_rect.collidepoint(mouse_x, mouse_y):
                        selected_tower.upgrade()
                        
                    # Sell button
                    sell_rect = pygame.Rect(SCREEN_WIDTH - 150, SCREEN_HEIGHT - 50, 140, 40)
                    if sell_rect.collidepoint(mouse_x, mouse_y):
                        selected_tower.sell()
                        towers.remove(selected_tower)
                        selected_tower = None
                        
            # Placing tower
            elif placing_tower:
                # Check if valid position (not on path, not on other towers, not on castle)
                valid_position = True
                
                # Check if on path
                for i in range(len(path) - 1):
                    start_x, start_y = path[i]
                    end_x, end_y = path[i + 1]
                    
                    # Simple check if near path
                    if (abs(mouse_x - start_x) < 50 or abs(mouse_x - end_x) < 50) and \
                       (abs(mouse_y - start_y) < 50 or abs(mouse_y - end_y) < 50):
                        valid_position = False
                        break
                        
                # Check if on castle
                if (mouse_x > castle.x - 50 and mouse_x < castle.x + castle.width + 50 and
                    mouse_y > castle.y - 50 and mouse_y < castle.y + castle.height + 50):
                    valid_position = False
                    
                # Check if on other towers
                for tower in towers:
                    if (abs(mouse_x - tower.x) < 50 and abs(mouse_y - tower.y) < 50):
                        valid_position = False
                        break
                        
                # Check if on UI
                if mouse_y < 70 or mouse_x > SCREEN_WIDTH - 200:
                    valid_position = False
                    
                if valid_position:
                    # Deduct cost and place tower
                    for button in tower_buttons:
                        if button["type"] == selected_tower_type:
                            coins -= button["cost"]
                            break
                    towers.append(Tower(mouse_x - 20, mouse_y - 20, selected_tower_type))
                    
                placing_tower = False
                selected_tower_type = None
    
    if game_state == "playing" and not paused:
        # Spawn enemies for current wave
        if not wave_in_progress:
            start_wave()
        elif enemies_spawned < enemies_to_spawn:
            spawn_timer += 1
            if spawn_timer >= 60:  # Spawn enemy every second
                spawn_enemy()
                spawn_timer = 0
        elif len(enemies) == 0 and enemies_spawned >= enemies_to_spawn:
            # Wave completed
            wave += 1
            wave_in_progress = False
            coins += 50 + wave * 10  # Bonus for completing wave
            
        # Move enemies
        for enemy in enemies[:]:
            enemy.move(path)
            if enemy.reached_castle():
                castle.health -= 50
                lives -= 1
                create_explosion(enemy.x, enemy.y, RED)
                enemies.remove(enemy)
                coins_list.append(Coin(enemy.x, enemy.y))  # Drop coin
            elif enemy.is_dead():
                create_explosion(enemy.x + enemy.width//2, enemy.y + enemy.height//2, GREEN)
                coins += enemy.reward
                score += enemy.reward * 10
                coins_list.append(Coin(enemy.x, enemy.y))  # Drop coin
                enemies.remove(enemy)
                
        # Towers shoot at enemies
        for tower in towers:
            tower.shoot(enemies, projectiles)
            
        # Move projectiles
        for projectile in projectiles[:]:
            projectile.move()
            if projectile.hit_target(enemies):
                create_explosion(projectile.x, projectile.y, projectile.color)
                projectiles.remove(projectile)
            # Remove projectiles that go off screen
            elif projectile.is_off_screen():
                projectiles.remove(projectile)
                
        # Update particles
        for particle in particles[:]:
            particle.update()
            if particle.is_dead():
                particles.remove(particle)
                
        # Check coin collection
        for coin in coins_list[:]:
            if coin.check_collection(castle):
                coins += 5
                coins_list.remove(coin)
                
        # Check game over conditions
        if castle.health <= 0 or lives <= 0:
            game_state = "game_over"
        elif wave > 10:
            game_state = "victory"
    
    # Drawing
    screen.fill(LIGHT_BLUE)
    
    # Draw background elements
    pygame.draw.rect(screen, GREEN, (0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))  # Ground
    
    # Draw path
    draw_path()
    
    # Draw castle
    castle.draw(screen)
    
    # Draw enemies
    for enemy in enemies:
        enemy.draw(screen)
        
    # Draw towers
    for tower in towers:
        tower.draw(screen)
        
    # Draw projectiles
    for projectile in projectiles:
        projectile.draw(screen)
        
    # Draw coins
    for coin in coins_list:
        coin.draw(screen)
        
    # Draw particles
    for particle in particles:
        particle.draw(screen)
        
    # Draw UI
    draw_ui()
    
    # Draw tower placement preview
    if placing_tower:
        mouse_x, mouse_y = pygame.mouse.get_pos()
        # Find matching button to get color
        for button in tower_buttons:
            if button["type"] == selected_tower_type:
                color = button["color"]
                pygame.draw.rect(screen, color, (mouse_x - 20, mouse_y - 20, 40, 40), 2)
                break
    
    # Draw game over/victory screen
    if game_state != "playing":
        draw_game_over()
        
    # Draw pause screen
    if paused:
        draw_pause_screen()
    
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()