import pygame
import sys
from constants import *
from game import GameState
from renderer import Renderer

def main():
    renderer = Renderer()
    clock = pygame.time.Clock()
    
    # State: 'MENU', 'PLAYING', 'GAME_OVER'
    state = 'MENU'
    selected_diff_index = 2 # Normal by default
    game_state = None
    fps = GAME_SPEED

    while True:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if state == 'MENU':
                    if event.key == pygame.K_UP:
                        selected_diff_index = (selected_diff_index - 1) % len(DIFFICULTIES)
                    elif event.key == pygame.K_DOWN:
                        selected_diff_index = (selected_diff_index + 1) % len(DIFFICULTIES)
                    elif event.key == pygame.K_RETURN:
                        fps = DIFFICULTIES[selected_diff_index][1]
                        game_state = GameState()
                        state = 'PLAYING'
                
                elif state == 'PLAYING':
                    if game_state.game_over:
                        if event.key == pygame.K_SPACE:
                            state = 'MENU'
                    else:
                        if event.key == pygame.K_UP:
                            game_state.snake.change_direction(UP)
                        elif event.key == pygame.K_DOWN:
                            game_state.snake.change_direction(DOWN)
                        elif event.key == pygame.K_LEFT:
                            game_state.snake.change_direction(LEFT)
                        elif event.key == pygame.K_RIGHT:
                            game_state.snake.change_direction(RIGHT)

        # Update and Render
        if state == 'MENU':
            renderer.draw_menu(selected_diff_index)
        elif state == 'PLAYING':
            if not game_state.game_over:
                game_state.update()
            renderer.draw(game_state)
        
        clock.tick(fps)

if __name__ == '__main__':
    main()
