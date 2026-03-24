import pygame
import math

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Planet Simulation")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 24)

G = 6.67430e-11  # Gravitational constant
SCALE = 6e-11 
DT = 86400

current_scale = SCALE
MIN_SCALE = 1e-12
MAX_SCALE = 1e-8

mode = "solar"
next_mass = 5.972e24  # Earth mass for new bodies in sandbox
next_radius = 4  # Default radius for new bodies

# Stellar Main Sequence star types
star_types = {
    'O': {'mass': 60 * 1.989e30, 'radius': 15, 'color': (150, 150, 255)},
    'B': {'mass': 18 * 1.989e30, 'radius': 7, 'color': (180, 180, 255)},
    'A': {'mass': 3.2 * 1.989e30, 'radius': 2.5, 'color': (200, 200, 255)},
    'F': {'mass': 1.7 * 1.989e30, 'radius': 1.3, 'color': (220, 220, 255)},
    'G': {'mass': 1.1 * 1.989e30, 'radius': 1, 'color': (255, 255, 200)},
    'K': {'mass': 0.8 * 1.989e30, 'radius': 0.8, 'color': (255, 220, 150)},
    'M': {'mass': 0.3 * 1.989e30, 'radius': 0.5, 'color': (255, 150, 100)},
}
current_star_type = 'G'


class Body:
    def __init__(self, x, y, vx, vy, mass, radius, color):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.mass = mass
        self.radius = radius
        self.color = color
        self.trail = []

    def update_position(self, bodies):
        fx = fy = 0
        for other in bodies:
            if other != self:
                dx = other.x - self.x
                dy = other.y - self.y
                r = math.sqrt(dx*dx + dy*dy)
                if r > 0:
                    # Formula: F = G * (m1 * m2) / r^2
                    f = G * self.mass * other.mass / (r*r)
                    fx += f * dx / r
                    fy += f * dy / r
        
        # Formula: a = F / m  (based on F = ma)
        ax = fx / self.mass
        ay = fy / self.mass
        self.vx += ax * DT
        self.vy += ay * DT
        self.x += self.vx * DT
        self.y += self.vy * DT
        
        self.trail.append((int(self.x * current_scale + WIDTH//2), int(self.y * current_scale + HEIGHT//2)))
        if len(self.trail) > 200:
            self.trail.pop(0)

    def draw(self, screen):
        if len(self.trail) > 1:
            pygame.draw.lines(screen, (50, 50, 50), False, self.trail, 1)
        
        screen_x = int(self.x * current_scale + WIDTH // 2)
        screen_y = int(self.y * current_scale + HEIGHT // 2)
        pygame.draw.circle(screen, self.color, (screen_x, screen_y), self.radius)


solar_bodies = [
    Body(0, 0, 0, 0, 1.989e30, 8, (255, 255, 0)),  # Sun
    Body(5.79e10, 0, 0, 47360, 3.301e23, 2, (169, 169, 169)),  # Mercury
    Body(1.082e11, 0, 0, 35020, 4.867e24, 3, (255, 165, 0)),  # Venus
    Body(1.496e11, 0, 0, 29780, 5.972e24, 4, (0, 100, 255)),  # Earth
    Body(1.496e11 + 3.84e8, 0, 0, 29780 + 1022, 7.342e22, 1, (192, 192, 192)),  # Moon (added for fun)
    Body(279e11, 0, 0, 24077, 6.39e23, 3, (255, 100, 0)),  # Mars
    Body(7.786e11, 0, 0, 13070, 1.898e27, 6, (200, 150, 100)),  # Jupiter
    Body(1.432e12, 0, 0, 9680, 5.683e26, 5, (250, 200, 100)),  # Saturn
    Body(2.867e12, 0, 0, 6810, 8.681e25, 4, (100, 200, 255)),  # Uranus
    Body(4.515e12, 0, 0, 5430, 1.024e26, 4, (0, 0, 255)),  # Neptune
    Body(5.906e12, 0, 0, 4670, 1.309e22, 2, (150, 100, 50)),  # Pluto
]

bodies = solar_bodies.copy()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_z:
                for body in bodies:
                    body.trail = []
            elif event.key == pygame.K_m:
                if mode == "solar":
                    mode = "sandbox"
                    bodies = [Body(0, 0, 0, 0, 1.989e30, 8, (255, 255, 0))]  # Default sun
                    current_scale = SCALE
                    for body in bodies:
                        body.trail = []
                else:
                    mode = "solar"
                    bodies = solar_bodies.copy()
                    current_scale = SCALE
                    for body in bodies:
                        body.trail = []
            elif mode == "sandbox":
                if event.key == pygame.K_EQUALS or event.key == pygame.K_PLUS:
                    next_mass *= 1.1
                elif event.key == pygame.K_MINUS:
                    next_mass /= 1.1
                elif event.key == pygame.K_LEFTBRACKET:
                    next_radius = max(1, next_radius - 1)
                elif event.key == pygame.K_RIGHTBRACKET:
                    next_radius += 1
                elif event.key == pygame.K_u:
                    bodies[0].mass *= 1.1
                elif event.key == pygame.K_d:
                    bodies[0].mass /= 1.1
                elif event.key == pygame.K_r:
                    bodies[0].radius = int(bodies[0].radius * 1.1)
                elif event.key == pygame.K_e:
                    bodies[0].radius = max(1, int(bodies[0].radius / 1.1))
                elif event.key == pygame.K_t:
                    types = list(star_types.keys())
                    current_index = types.index(current_star_type)
                    current_index = (current_index + 1) % len(types)
                    current_star_type = types[current_index]
                    bodies[0].mass = star_types[current_star_type]['mass']
                    bodies[0].radius = star_types[current_star_type]['radius']
                    bodies[0].color = star_types[current_star_type]['color']

        elif event.type == pygame.MOUSEBUTTONDOWN and mode == "sandbox":
            if event.button == 1:  # Left click to add body
                mx, my = event.pos
                x = (mx - WIDTH // 2) / current_scale
                y = (my - HEIGHT // 2) / current_scale
                r = math.sqrt(x * x + y * y)
                if r > 0 and len(bodies) > 0:  # Ensure sun exists
                    v = math.sqrt(G * bodies[0].mass / r)  # Circular orbit velocity
                    vx = -v * y / r
                    vy = v * x / r
                    radius = next_radius
                    color = (0, 100 + int(next_mass / 1e24) * 10 % 155, 255)  # Vary color
                    bodies.append(Body(x, y, vx, vy, next_mass, radius, color))

        elif event.type == pygame.MOUSEWHEEL:
            if event.y > 0:
                current_scale *= 1.1
            else:
                current_scale /= 1.1
            current_scale = max(MIN_SCALE, min(MAX_SCALE, current_scale))
            # Clear trails on zoom change
            for body in bodies:
                body.trail = []
      
    
    screen.fill((0, 0, 0))
    
    for body in bodies:
        body.update_position(bodies)
        body.draw(screen)
    
    # HUD
    if mode == "sandbox":
        hud_text = f"Mode: Sandbox | Scale: {current_scale:.2e} | Star: {current_star_type} | Next Mass: {next_mass:.2e} | Next Size: {next_radius}"
    else:
        hud_text = f"Mode: Solar | Scale: {current_scale:.2e}"
    scale_text = font.render(hud_text, True, (255, 255, 255))
    screen.blit(scale_text, (10, 10))
    
    # Instructions
    if mode == "solar":
        instructions = [
            "M: Switch to Sandbox",
            "Z: Clear trails",
            "Mouse wheel: Zoom in/out"
        ]
    else:
        instructions = [
            "M: Switch to Solar",
            "Z: Clear trails",
            "Mouse wheel: Zoom in/out",
            "+/-: Adjust next body mass",
            "[/]: Adjust next body size",
            "U/D: Adjust sun mass",
            "R/E: Adjust sun size",
            "T: Cycle star type (Main Sequence)",
            "Left click: Add orbiting body"
        ]
    
    for i, line in enumerate(instructions):
        instr_text = font.render(line, True, (200, 200, 200))
        screen.blit(instr_text, (10, 40 + i * 20))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit() 