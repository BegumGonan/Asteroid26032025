from if3_game.engine import Sprite, Layer, Text, Game
from pyglet.window import key
from math import radians, cos, sin
from random import randint
 
RESOLUTION=[800, 600]
CENTER = [RESOLUTION[0]/2, RESOLUTION[1]/2]

class AsteroidGame(Game):

    def __init__(self):
        super().__init__()

        self.background_layer = Layer()
        self.background_layer.add(Sprite("images/background.jpg"))

        self.game_layer = Layer()
        self.ship = Ship(CENTER)
        self.game_layer.add(self.ship)

        self.ui_layer = UILayer(self.ship)

        self.add(self.background_layer, self.game_layer, self.ui_layer)
        self.asteroids = []

        self.initialize()

    def initialize(self):

        for asteroid in self.asteroids:
            asteroid.level = 1
            asteroid.destroy()

        self.asteroids = []

        self.ship.destroy()
        
        self.ship = Ship(CENTER)
        self.game_layer.add(self.ship)

        self.ui_layer.ship = self.ship

        print("Asteroid".center(89, "-"))
        self.asteroids.append(Asteroid((0,0), (50,65), rotation_speed = 30))
        self.asteroids.append(Asteroid((800,600), (-50,-65), rotation_speed = 30))

        for asteroid in self.asteroids:
            self.game_layer.add(asteroid)


class UILayer(Layer):

    def __init__(self, ship):
        super().__init__()

        self.ship = ship
        heart_position = (10, 580)

        self.life_sprites = []

        self.game_over = Text(f"", (400, 300), 50, anchor = "center")
        self.add(self.game_over)

        for n in range(self.ship.hp):
            x, y = heart_position
            x += 19 * n
            life_sprite = Sprite("images/life.png", (x, y))
            self.add(life_sprite)
            self.life_sprites.append(life_sprite)

    def update(self, dt):
        super().update(dt)

        for n in range(len(self.life_sprites)):
            if n < self.ship.hp:
                self.life_sprites[n].opacity = 255
            else:
                self.life_sprites[n].opacity = 0

        if self.ship.hp <= 0:
            self.game_over.text = "Game Over"
        else:
            self.game_over.text = ""

    def on_key_press(self, k, modifiers):

        if self.ship.hp <= 0 and k == key.SPACE:
            self.game.initialize()


class SpaceElement(Sprite):
   
    def __init__(self, image, position, image_anchor, initial_speed = [0, 0]):
        super().__init__(image, position, anchor = image_anchor, collision_shape = "circle")
 
        self.speed = initial_speed
 
    def update(self, dt):
        super().update(dt)
 
        x, y = self.position
        speed_x, speed_y = self.speed
 
        x += speed_x * dt
        y += speed_y * dt
 
        if y > 664:
            y = -64
        elif y < -64:
            y = 664
        
        if x > 864:
             x = -64
        elif x < -64:
            x = 864
       
        self.position = x, y
     
 
class Asteroid(SpaceElement):
 
    def __init__(self, position, initial_speed, rotation_speed, level = 3):
        stats = {
            3: {
                "image": "images/asteroid128.png",
                "anchor": (64, 64)
                },
            2: {
                "image": "images/asteroid64.png",
                "anchor": (32, 32)
                },
            1: {
                "image": "images/asteroid32.png",
                "anchor": (16, 16)
                }
        }
        self.level = level
        image = stats[self.level]["image"]
        anchor = stats[self.level]["anchor"]

        super().__init__(image, position, anchor, initial_speed)
        self.rotation_speed = rotation_speed
 
    def update(self, dt):
        super().update(dt)
        self.rotation += self.rotation_speed * dt

    def pop_asteroid(self):
        level = self.level -1

        if level <= 0:
            return
        speed_x = randint(-60, 60)
        speed_y = randint(-60, 60)
        astero_speed = speed_x, speed_y

        astero_rotation_speed = randint(-30, 30)

        asteroid = Asteroid(self.position, astero_speed, astero_rotation_speed, level)
        self.layer.add(asteroid)
        self.layer.game.asteroids.append(asteroid)

    def on_collision(self, other):
        super().on_collision(other)

        if isinstance(other, Ship):
            other.destroy()
        elif isinstance(other, Bullet):
            other.destroy()
            self.destroy()

    def destroy(self):
        if not self.is_destroyed:
            for _ in range(3):
                self.pop_asteroid()
        super().destroy()


class Ship(SpaceElement):

    def __init__(self, position):
        super().__init__("images/ship.png", position, (32, 64))
        self.hp = 3
        self.rotation_speed = 0
        self.acceleration = 0
        self.shooting = False
        self.cool_down = 0.0
        self.invincible = 0.0
       
    def update(self,dt):
        speed_x, speed_y = self.speed

        angle = radians(-self.rotation + 90)
        acc_y = sin(angle) * self.acceleration
        acc_x = cos(angle) * self.acceleration

        speed_x += acc_x * dt
        speed_y += acc_y * dt
        
        self.speed = speed_x, speed_y
        super().update(dt)
        self.rotation += self.rotation_speed * dt
 
        if self.shooting:
            if self.cool_down <= 0.0:
                self.shoot()
                self.cool_down = 0.25
            else:
                self.cool_down -= dt

        if self.invincible > 0.0:
            self.invincible -= dt
            self.opacity = 125
        else:
            self.opacity = 255

    def shoot(self):

        bullet_speed = 300
        angle = radians(-self.rotation + 90)

        speed_x = cos(angle) * bullet_speed
        speed_y = sin(angle) * bullet_speed

        bullet = Bullet(self.position, [speed_x,speed_y], self.rotation)

        self.layer.add(bullet)
 
    def on_key_press(self, k, modifiers):
        if k == key.RIGHT:
            self.rotation_speed += 90
        if k == key.LEFT:
            self.rotation_speed -= 90
        if k == key.UP or k == key.SPACE:
            self.acceleration = 100
        if k == key.LCTRL or k == key.RCTRL:
            self.shooting = True
 
    def on_key_release(self, k, modifers):
        if k == key.RIGHT:
            self.rotation_speed -= 90
        if k == key.LEFT:
            self.rotation_speed += 90
        if k == key.UP or k == key.SPACE:
            self.acceleration = 0
        if k == key.LCTRL or k == key.RCTRL:
            self.shooting = False

    def destroy(self):
        if self.invincible <= 0.0:
            self.hp -= 1
            if self.hp <= 0:
                super().destroy()
            else:
                self.invincible = 3.0


class Bullet(SpaceElement):

    def __init__(self,position, initial_speed, rotation):
        super().__init__("images/bullet.png", position, (8,8), initial_speed)
        self.rotation = rotation
        self.start_position = position    #pour tuer bullet avec distance
        self.life_time = 3.0
        self.active = True

    def update(self,dt):
        super().update(dt)
        self.life_time -= dt

        if self.life_time <= 0:
            self.destroy()
    
    def destroy(self):
        super().destroy()