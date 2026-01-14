import random
from constants import *

class Snake:
    def __init__(self):
        self.body = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        self.direction = RIGHT
        self.grow = False

    def update(self):
        head_x, head_y = self.body[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)
        
        self.body.insert(0, new_head)
        if not self.grow:
            self.body.pop()
        else:
            self.grow = False

    def change_direction(self, new_dir):
        # Prevent reversing
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.direction = new_dir

    def check_collision(self):
        head = self.body[0]
        
        # Wall collision
        if head[0] < 0 or head[0] >= SCREEN_WIDTH or head[1] < 0 or head[1] >= SCREEN_HEIGHT:
            return True
            
        # Self collision
        if head in self.body[1:]:
            return True
            
        return False

class Food:
    def __init__(self):
        self.position = (0, 0)
        self.randomize_position()

    def randomize_position(self):
        self.position = (
            random.randrange(0, SCREEN_WIDTH // BLOCK_SIZE) * BLOCK_SIZE,
            random.randrange(0, SCREEN_HEIGHT // BLOCK_SIZE) * BLOCK_SIZE
        )

class GameState:
    def __init__(self):
        self.snake = Snake()
        self.food = Food()
        self.score = 0
        self.game_over = False

    def update(self):
        if self.game_over:
            return

        self.snake.update()

        # Eat food
        if self.snake.body[0] == self.food.position:
            self.snake.grow = True
            self.score += 10
            self.food.randomize_position()
            # Ensure food doesn't spawn on snake body
            while self.food.position in self.snake.body:
                self.food.randomize_position()

        # Collision with walls/self
        if self.snake.check_collision():
            self.game_over = True
