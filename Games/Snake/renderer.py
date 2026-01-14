import pygame
from constants import *

class Renderer:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption('Snake Game')
        self.font = pygame.font.SysFont('Arial', 24)
        self.medium_font = pygame.font.SysFont('Arial', 32)
        self.large_font = pygame.font.SysFont('Arial', 48)

    def draw_menu(self, selected_index):
        self.screen.fill(COLOR_BLACK)
        
        title = self.large_font.render('SNAKE GAME', True, COLOR_GREEN)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, SCREEN_HEIGHT // 6))
        
        instruction = self.font.render('Select Difficulty:', True, COLOR_WHITE)
        self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, SCREEN_HEIGHT // 3))
        
        for i, (label, speed) in enumerate(DIFFICULTIES):
            color = COLOR_WHITE
            if i == selected_index:
                color = COLOR_GREEN
                label = f"> {label} <"
                
            diff_text = self.medium_font.render(label, True, color)
            self.screen.blit(diff_text, (SCREEN_WIDTH // 2 - diff_text.get_width() // 2, SCREEN_HEIGHT // 2 + i * 40))
            
        pygame.display.flip()

    def draw(self, game_state):
        self.screen.fill(COLOR_BLACK)
        
        # Draw snake
        for segment in game_state.snake.body:
            pygame.draw.rect(self.screen, COLOR_GREEN, (segment[0], segment[1], BLOCK_SIZE, BLOCK_SIZE))
            
        # Draw food
        pygame.draw.rect(self.screen, COLOR_RED, (game_state.food.position[0], game_state.food.position[1], BLOCK_SIZE, BLOCK_SIZE))
        
        # Draw score
        score_text = self.font.render(f'Score: {game_state.score}', True, COLOR_WHITE)
        self.screen.blit(score_text, (10, 10))
        
        if game_state.game_over:
            self.draw_game_over(game_state.score)
            
        pygame.display.flip()

    def draw_game_over(self, score):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        msg = self.large_font.render('GAME OVER', True, COLOR_RED)
        score_msg = self.font.render(f'Final Score: {score}', True, COLOR_WHITE)
        retry_msg = self.font.render('Press SPACE to Restart', True, COLOR_WHITE)
        
        self.screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, SCREEN_HEIGHT // 3))
        self.screen.blit(score_msg, (SCREEN_WIDTH // 2 - score_msg.get_width() // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(retry_msg, (SCREEN_WIDTH // 2 - retry_msg.get_width() // 2, SCREEN_HEIGHT * 2 // 3))
