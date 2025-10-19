import pygame
from pygame.locals import *
import time
import random

BACKGROUND_COLOR = (0, 0, 0)
SIZE = 40

class Food:
    def __init__(self, parent_screen):
        # Inicializa la comida en el juego
        self.apple = pygame.image.load("resources/apple.jpg").convert()
        self.parent_screen = parent_screen
        self.x = SIZE * 3
        self.y = SIZE * 3

    def draw(self):
        # Dibuja la comida en la pantalla
        self.parent_screen.blit(self.apple, (self.x, self.y))
        pygame.display.flip()

    def move(self, snake):
        # Cambia la posición de la comida a una nueva ubicación aleatoria
        while True:
            self.x = random.randint(0, 24) * SIZE
            self.y = random.randint(0, 19) * SIZE
            # Verifica que la nueva posición no esté ocupada por la serpiente
            if not any(self.x == snake.block_x[i] and self.y == snake.block_y[i] for i in range(snake.length)):
                break
        self.draw()


class Snake:
    def __init__(self, parent_screen, length):
        # Inicializa la serpiente con una longitud inicial y su posición
        self.length = length
        self.parent_screen = parent_screen
        self.block = pygame.image.load("resources/block.jpg").convert()
        self.block_x = [SIZE * i for i in range(length)]  # Posiciones iniciales en X
        self.block_y = [SIZE] * length  # Posiciones iniciales en Y
        self.direction = "down"

    def draw(self):
        # Dibuja la serpiente en la pantalla
        for i in range(self.length):
            self.parent_screen.blit(self.block, (self.block_x[i], self.block_y[i]))
        pygame.display.flip()

    def increase_length(self):
        # Incrementa la longitud de la serpiente
        self.length += 1
        self.block_x.append(-1)  # Añade un nuevo segmento fuera de la pantalla
        self.block_y.append(-1)

    def move_up(self):
        # Cambia la dirección de la serpiente hacia arriba
        self.direction = "up"

    def move_down(self):
        # Cambia la dirección de la serpiente hacia abajo
        self.direction = "down"

    def move_left(self):
        # Cambia la dirección de la serpiente hacia la izquierda
        self.direction = "left"

    def move_right(self):
        # Cambia la dirección de la serpiente hacia la derecha
        self.direction = "right"

    def walk(self):
        # Actualiza la posición de la serpiente en función de su dirección
        for i in range(self.length - 1, 0, -1):
            self.block_x[i] = self.block_x[i - 1]
            self.block_y[i] = self.block_y[i - 1]

        if self.direction == "up":
            self.block_y[0] -= SIZE
        elif self.direction == "down":
            self.block_y[0] += SIZE
        elif self.direction == "left":
            self.block_x[0] -= SIZE
        elif self.direction == "right":
            self.block_x[0] += SIZE

        self.draw()


class Game:
    def __init__(self):
        # Inicializa el juego, la serpiente, la comida y la música de fondo
        pygame.init()
        self.superficie = pygame.display.set_mode((1000, 800))
        self.snake = Snake(self.superficie, 6)
        self.snake.draw()
        pygame.mixer.init()
        self.food = Food(self.superficie)
        self.highscore_file = "highscore.txt"  # Archivo para guardar el highscore
        self.highscore = self.load_highscore()
        self.score_value = 0  # Inicializa el puntaje en 0

        # Cargar y reproducir música de fondo
        pygame.mixer.music.load("resources/mixkit-game-level-music-689.wav")
        pygame.mixer.music.play(-1)  # Reproduce en bucle infinito

        # Cargar la imagen de fondo
        self.background = pygame.image.load("resources/background.jpg").convert()

    def load_highscore(self):
        # Carga el puntaje más alto desde un archivo
        try:
            with open(self.highscore_file, "r") as file:
                return int(file.read().strip())
        except (FileNotFoundError, ValueError):
            return 0  # Si no existe el archivo o está vacío, el highscore es 0

    def save_highscore(self, score):
        # Guarda el puntaje más alto en un archivo
        with open(self.highscore_file, "w") as file:
            file.write(str(score))

    def collition(self, x1, x2, y1, y2):
        # Verifica si dos objetos colisionan
        if x1 >= x2 and x1 < x2 + SIZE:
            if y1 >= y2 and y1 < y2 + SIZE:
                return True
        return False

    def play(self):
        # Dibuja la imagen de fondo
        self.superficie.blit(self.background, (0, 0))

        # Dibuja los elementos del juego
        self.snake.walk()
        self.food.draw()

        # Dibuja el score después de los elementos del juego
        self.score()

        # Actualiza la pantalla
        pygame.display.flip()

        # Verificar colisión con la comida
        if self.collition(self.snake.block_x[0], self.food.x, self.snake.block_y[0], self.food.y):
            self.snake.increase_length()
            self.score_value += 1  # Incrementa el puntaje al comer una manzana
            sound = pygame.mixer.Sound("resources/mixkit-chewing-something-crunchy-2244.wav")
            sound.play()  # Reproduce el sonido
            self.food.move(self.snake)  # Pasa la serpiente como argumento

        # Verificar colisión con el cuerpo de la serpiente
        for i in range(1, self.snake.length):
            if self.collition(self.snake.block_x[0], self.snake.block_x[i], self.snake.block_y[0], self.snake.block_y[i]):
                sound = pygame.mixer.Sound("resources/mixkit-player-losing-or-failing-2042.wav")
                sound.play()  # Reproduce el sonido
                raise Exception("Perdiste")  # Lanza una excepción para activar game_over()

        # Verificar colisión con los bordes de la ventana
        if self.snake.block_x[0] < 0 or self.snake.block_x[0] >= 1000 or self.snake.block_y[0] < 0 or self.snake.block_y[0] >= 800:
            sound = pygame.mixer.Sound("resources/mixkit-player-losing-or-failing-2042.wav")
            sound.play()  # Reproduce el sonido
            raise Exception("Perdiste")  # Lanza una excepción para activar game_over()

    def score(self):
        # Dibuja el puntaje actual en la pantalla
        font = pygame.font.SysFont("arial", 30)
        score = font.render(f"Score: {self.score_value}", True, (255, 255, 255))
        self.superficie.blit(score, (800, 10))

    def game_over(self):
        # Muestra la pantalla de Game Over y compara el puntaje actual con el highscore
        self.superficie.fill(BACKGROUND_COLOR)
        font = pygame.font.SysFont("arial", 30)

        if self.score_value > self.highscore:
            self.save_highscore(self.score_value)
            line1 = font.render(f"New High Score: {self.score_value}!", True, (255, 255, 255))
            line2 = font.render(f"Previous High Score: {self.highscore}", True, (255, 255, 255))
        else:
            line1 = font.render(f"Your Score: {self.score_value}", True, (255, 255, 255))
            line2 = font.render(f"High Score: {self.highscore}", True, (255, 255, 255))

        self.superficie.blit(line1, (200, 300))
        self.superficie.blit(line2, (200, 350))
        pygame.display.flip()

    def run(self):
        # Bucle principal del juego
        self.running = True
        self.paused = False

        while self.running:
            for event in pygame.event.get():
                if event.type == KEYDOWN:
                    if event.key == K_ESCAPE:
                        self.running = False
                    elif event.key == K_UP:
                        self.snake.move_up()
                    elif event.key == K_DOWN:
                        self.snake.move_down()
                    elif event.key == K_LEFT:
                        self.snake.move_left()
                    elif event.key == K_RIGHT:
                        self.snake.move_right()
                elif event.type == QUIT:
                    self.running = False
            try:
                if not self.paused:
                    self.play()
            except Exception as e:
                self.game_over()
                self.paused = True

            time.sleep(0.2)


if __name__ == "__main__":
    # Inicia el juego
    game = Game()
    game.run()





