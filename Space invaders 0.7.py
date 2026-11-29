import pygame
from pygame import mixer
from pygame.locals import *
import random


pygame.mixer.pre_init(44100, -16, 2, 512)
mixer.init()
pygame.init()


#define fps
clock = pygame.time.Clock()
fps = 60

#define window
screen_width = 800
screen_height = 600

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption('Space Invanders')


#define fonts
font30 = pygame.font.SysFont('Constantia', 30)
font40 = pygame.font.SysFont('Constantia', 40)


#load sounds
explosion_fx = pygame.mixer.Sound("img/explosion.wav")
explosion_fx.set_volume(0.25)

explosion2_fx = pygame.mixer.Sound("img/explosion2.wav")
explosion2_fx.set_volume(0.25)

laser_fx = pygame.mixer.Sound("img/laser.wav")
laser_fx.set_volume(0.25)


#define game variables
rows = 5
cols = 5
alien_direction = 1
alien_speed = 1
alien_drop = 20
alien_cooldown = 1000 #bullet cooldown in milliseconds
last_alien_shot = pygame.time.get_ticks()
tracking_alien_cooldown = 1500
last_tracking_alien_shot = pygame.time.get_ticks()
countdown = 3
last_count = pygame.time.get_ticks()
game_over = 0 #0 is not a game over, 1 means player has won, -1 means player has lost

#define colours
red = (255, 0, 0)
green = (0, 255, 0)
white = (255, 255, 255)



#load image
bg = pygame.image.load("img/bg.png")

def draw_bg():
	screen.blit(bg, (0, 0))


#define function for creating text
def draw_text(text, font, text_col, x, y):
	img = font.render(text, True, text_col)
	screen.blit(img, (x, y))



#create spaceship class
class Spaceship(pygame.sprite.Sprite):
	def __init__(self, x, y, health):
		pygame.sprite.Sprite.__init__(self)
		self.image = pygame.image.load("img/spaceship.png")
		self.image = pygame.transform.smoothscale(self.image, (50, 50))
		self.rect = self.image.get_rect()
		self.rect.center = [x, y]
		self.lives = health
		self.last_shot = pygame.time.get_ticks()
		


	def update(self):
		#set movement speed
		speed = 8
		#set a cooldown variable
		cooldown = 500 #milliseconds
		game_over = 0
		
		if pygame.sprite.spritecollide(spaceship, alien_group, True):
			spaceship.lives -= 1
			explosion2_fx.play()
			#reduce spaceship health
			explosion = Explosion(self.rect.centerx, self.rect.centery, 1)
			explosion_group.add(explosion)


		#get key press
		key = pygame.key.get_pressed()
		if key[pygame.K_LEFT] and self.rect.left > 0:
			self.rect.x -= speed
		if key[pygame.K_RIGHT] and self.rect.right < screen_width:
			self.rect.x += speed

		#record current time
		time_now = pygame.time.get_ticks()
		#shoot
		if key[pygame.K_SPACE] and time_now - self.last_shot > cooldown:
			laser_fx.play()
			bullet = Bullets(self.rect.centerx, self.rect.top)
			bullet_group.add(bullet)
			self.last_shot = time_now


		#update mask
		self.mask = pygame.mask.from_surface(self.image)


		#draw health bar
		if self.lives <=0:
			explosion = Explosion(self.rect.centerx, self.rect.centery, 3)
			explosion_group.add(explosion)
			self.kill()
			game_over = -1
		return game_over



#create Bullets class
class Bullets(pygame.sprite.Sprite):
    def __init__(self, x, y):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("img/bullet.png")
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]

    def update(self):
        self.rect.y -= 5

        if self.rect.bottom < 0:
            self.kill()
            return

        # Collision with regular aliens
        if pygame.sprite.spritecollide(self, alien_group, True):
            self.kill()
            explosion_fx.play()
            explosion = Explosion(self.rect.centerx, self.rect.centery, 2)
            explosion_group.add(explosion)

        # Collision with tracking alien
        elif pygame.sprite.spritecollide(self, tracking_alien_group, False):

            self.kill()

            tracking_alien = tracking_alien_group.sprites()[0]
            tracking_alien.health -= 1

            # Destroy tracking alien after 3 hits
            if tracking_alien.health <= 0:
                explosion_fx.play()

                explosion = Explosion(tracking_alien.rect.centerx,tracking_alien.rect.centery,3)
                explosion_group.add(explosion)
                tracking_alien.kill()

        # Explosion and destruction




#create Aliens class
class Aliens(pygame.sprite.Sprite):
	def __init__(self, x, y):
		pygame.sprite.Sprite.__init__(self)
		self.image = pygame.image.load("img/alien" + str(random.randint(1, 5)) + ".png")
		self.image = pygame.transform.smoothscale(self.image, (50, 50))
		self.rect = self.image.get_rect()
		self.rect.center = [x, y]


	def update(self):
		self.rect.x += self.move_direction
		self.move_counter += 1
		if abs(self.move_counter) > 300:
			self.move_direction *= -1
			self.move_counter *= self.move_direction


class Tracking_Alien(pygame.sprite.Sprite):
	def __init__(self, x, y):
		pygame.sprite.Sprite.__init__(self)
		self.image = pygame.image.load("img/alien6.png")
		self.image = pygame.transform.smoothscale(self.image, (60, 60))
		self.rect = self.image.get_rect()
		self.rect.center = [x, y]
		self.speed = 3
		self.health = 3

	def update(self):


		player_x = spaceship.rect.centerx
		alien_x = self.rect.centerx

    # Move right if the player is to the right
		if player_x > alien_x:
			self.rect.x += self.speed

    # Move left if the player is to the left
		elif player_x < alien_x:
			self.rect.x -= self.speed

		if self.rect.left < 0:
			self.rect.left = 0
		if self.rect.right > screen_width:
			self.rect.right = screen_width




#create Alien Bullets class
class Alien_Bullets(pygame.sprite.Sprite):
	def __init__(self, x, y):
		pygame.sprite.Sprite.__init__(self)
		self.image = pygame.image.load("img/alien_bullet.png")
		self.rect = self.image.get_rect()
		self.rect.center = [x, y]

	def update(self):
		self.rect.y += 2
		if self.rect.top > screen_height:
			self.kill()
		if pygame.sprite.spritecollide(self, spaceship_group, False, pygame.sprite.collide_mask):
			self.kill()
			explosion2_fx.play()
			#reduce spaceship health
			spaceship.lives -= 1
			explosion = Explosion(self.rect.centerx, self.rect.centery, 1)
			explosion_group.add(explosion)




#create Explosion class
class Explosion(pygame.sprite.Sprite):
	def __init__(self, x, y, size):
		pygame.sprite.Sprite.__init__(self)
		self.images = []
		for num in range(1, 6):
			img = pygame.image.load(f"img/exp{num}.png")
			if size == 1:
				img = pygame.transform.scale(img, (20, 20))
			if size == 2:
				img = pygame.transform.scale(img, (40, 40))
			if size == 3:
				img = pygame.transform.scale(img, (160, 160))
			#add the image to the list
			self.images.append(img)
		self.index = 0
		self.image = self.images[self.index]
		self.rect = self.image.get_rect()
		self.rect.center = [x, y]
		self.counter = 0


	def update(self):
		explosion_speed = 3
		#update explosion animation
		self.counter += 1

		if self.counter >= explosion_speed and self.index < len(self.images) - 1:
			self.counter = 0
			self.index += 1
			self.image = self.images[self.index]

		#if the animation is complete, delete explosion
		if self.index >= len(self.images) - 1 and self.counter >= explosion_speed:
			self.kill()




#create sprite groups
spaceship_group = pygame.sprite.Group()
bullet_group = pygame.sprite.Group()
alien_group = pygame.sprite.Group()
alien_bullet_group = pygame.sprite.Group()
explosion_group = pygame.sprite.Group()
tracking_alien_group = pygame.sprite.Group()


def create_aliens():
	#generate aliens
	for row in range(rows):
		for item in range(cols):
			alien = Aliens(100 + item * 100, 100 + row * 70)
			alien_group.add(alien)

create_aliens()

def update_alien_formation():
    global alien_direction

    # Check if any alien is about to reach the screen edge
    for alien in alien_group:
        if alien.rect.right + alien_speed * alien_direction >= screen_width or alien.rect.left + alien_speed * alien_direction <= 0:

            # Reverse the formation direction
            alien_direction *= -1

            # Move every alien down
            for alien in alien_group:
                alien.rect.y += alien_drop

            break

    # Move all aliens horizontally together
    for alien in alien_group:
        alien.rect.x += alien_speed * alien_direction

def increase_alien_speed():
    global alien_speed

    aliens_remaining = len(alien_group)

    if aliens_remaining <= 5:
        alien_speed = 4

    elif aliens_remaining <= 10:
        alien_speed = 3

    elif aliens_remaining <= 15:
        alien_speed = 2

    else:
        alien_speed = 1


#create player
spaceship = Spaceship(int(screen_width / 2), screen_height - 100, 3)
spaceship_group.add(spaceship)

tracking_alien = Tracking_Alien(int(screen_width / 2), 40)
tracking_alien_group.add(tracking_alien)



run = True
while run:

	clock.tick(fps)

	#draw background
	draw_bg()


	if countdown == 0:
		#create random alien bullets
		#record current time
		time_now = pygame.time.get_ticks()
		#shoot
		if time_now - last_alien_shot > alien_cooldown and len(alien_bullet_group) < 5 and len(alien_group) > 0:
			attacking_alien = random.choice(alien_group.sprites())
			alien_bullet = Alien_Bullets(attacking_alien.rect.centerx, attacking_alien.rect.bottom)
			alien_bullet_group.add(alien_bullet)
			last_alien_shot = time_now


		if time_now - last_tracking_alien_shot > tracking_alien_cooldown:

			if len(tracking_alien_group) > 0 and len(alien_bullet_group) < 5:
				tracking_alien = tracking_alien_group.sprites()[0]

				alien_bullet = Alien_Bullets(tracking_alien.rect.centerx,tracking_alien.rect.bottom)

				alien_bullet_group.add(alien_bullet)
				last_tracking_alien_shot = time_now


		#check if all the aliens have been killed
		if len(alien_group) == 0:
			game_over = 1

		if game_over == 0:
			#update spaceship
			game_over = spaceship.update()

			#update sprite groups
			bullet_group.update()
			increase_alien_speed()
			update_alien_formation()
			tracking_alien_group.update()
			alien_bullet_group.update()
			
		
				
		else:
			if game_over == -1:
				draw_text('GAME OVER!', font40, white, int(screen_width / 2 - 100), int(screen_height / 2 + 50))
			if game_over == 1:
				draw_text('YOU WIN!', font40, white, int(screen_width / 2 - 100), int(screen_height / 2 + 50))

	if countdown > 0:
		draw_text('GET READY!', font40, white, int(screen_width / 2 - 110), int(screen_height / 2 + 50))
		draw_text(str(countdown), font40, white, int(screen_width / 2 - 10), int(screen_height / 2 + 100))
		count_timer = pygame.time.get_ticks()
		if count_timer - last_count > 1000:
			countdown -= 1
			last_count = count_timer


	#update explosion group	
	explosion_group.update()


	#draw sprite groups
	spaceship_group.draw(screen)
	bullet_group.draw(screen)
	alien_group.draw(screen)
	tracking_alien_group.draw(screen)
	alien_bullet_group.draw(screen)
	explosion_group.draw(screen)
	draw_text('Lives: ' + str(spaceship.lives), font30, white, 10, 10)


	#event handlers
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			run = False


	pygame.display.update()

pygame.quit()