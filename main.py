import pygame
import sys
import json
import os
import random

pygame.init()

WIDTH, HEIGHT = 400, 600
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 50, 50)
GREEN = (50, 200, 50)
BLUE = (50, 100, 200)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Racer Game")
        self.clock = pygame.time.Clock()
        
        self.load_settings()
        self.load_leaderboard()
        
        self.state = 'menu'
        self.player_name = ""
        
        self.score = 0
        self.distance = 0
        self.coins = 0
        self.speed = 5
        self.player_x = WIDTH // 2 - 25
        self.player_y = HEIGHT - 100
        self.player_color = RED
        self.powerup = None
        self.powerup_timer = 0
        
    def load_settings(self):
        if os.path.exists("settings.json"):
            with open("settings.json", "r") as f:
                self.settings = json.load(f)
        else:
            self.settings = {"sound": True, "car_color": "red", "difficulty": "easy"}
            
    def save_settings(self):
        with open("settings.json", "w") as f:
            json.dump(self.settings, f, indent=4)
            
    def load_leaderboard(self):
        if os.path.exists("leaderboard.json"):
            with open("leaderboard.json", "r") as f:
                self.leaderboard = json.load(f)
        else:
            self.leaderboard = []

    def save_score(self):
        self.leaderboard.append({"name": self.player_name, "score": self.score, "distance": self.distance})
        self.leaderboard.sort(key=lambda x: x['score'], reverse=True)
        self.leaderboard = self.leaderboard[:10]
        with open("leaderboard.json", "w") as f:
            json.dump(self.leaderboard, f, indent=4)

    def run(self):
        while True:
            if self.state == 'menu':
                self.show_menu()
            elif self.state == 'game':
                self.play_game()
            elif self.state == 'settings':
                self.show_settings()
            elif self.state == 'leaderboard':
                self.show_leaderboard()
            elif self.state == 'game_over':
                self.show_game_over()
            elif self.state == 'name_input':
                self.show_name_input()

    def show_name_input(self):
        font = pygame.font.SysFont(None, 36)
        active = True
        while active:
            self.screen.fill(BLACK)
            txt = font.render(f"Введите имя: {self.player_name}", True, WHITE)
            self.screen.blit(txt, (20, 200))
            
            txt_inst = font.render("Нажмите Enter для игры", True, GREEN)
            self.screen.blit(txt_inst, (20, 300))
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        if self.player_name:
                            self.state = 'game'
                            self.reset_game()
                            active = False
                    elif event.key == pygame.K_BACKSPACE:
                        self.player_name = self.player_name[:-1]
                    else:
                        self.player_name += event.unicode

    def show_menu(self):
        self.screen.fill(BLACK)
        font = pygame.font.SysFont(None, 40)
        
        play_rect = pygame.Rect(100, 150, 200, 50)
        lead_rect = pygame.Rect(100, 230, 200, 50)
        sett_rect = pygame.Rect(100, 310, 200, 50)
        quit_rect = pygame.Rect(100, 390, 200, 50)
        
        pygame.draw.rect(self.screen, RED, play_rect)
        pygame.draw.rect(self.screen, BLUE, lead_rect)
        pygame.draw.rect(self.screen, GREEN, sett_rect)

        self.screen.blit(font.render("Играть", True, WHITE), (155, 160))
        self.screen.blit(font.render("Лидеры", True, WHITE), (155, 240))
        self.screen.blit(font.render("Настройки", True, WHITE), (135, 320))
        self.screen.blit(font.render("Выход", True, WHITE), (155, 400))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if play_rect.collidepoint(event.pos):
                    self.state = 'name_input'
                if lead_rect.collidepoint(event.pos):
                    self.state = 'leaderboard'
                if sett_rect.collidepoint(event.pos):
                    self.state = 'settings'
                if quit_rect.collidepoint(event.pos):
                    pygame.quit()
                    sys.exit()

    def show_settings(self):
        font = pygame.font.SysFont(None, 36)
        
        while self.state == 'settings':
            self.screen.fill(BLACK)
            
            self.screen.blit(font.render("НАСТРОЙКИ", True, WHITE), (130, 50))
            self.screen.blit(font.render(f"Звук: {'Вкл' if self.settings['sound'] else 'Выкл'}", True, WHITE), (50, 150))
            self.screen.blit(font.render(f"Сложность: {self.settings['difficulty']}", True, WHITE), (50, 220))
            
            back_rect = pygame.Rect(100, 500, 200, 50)
            pygame.draw.rect(self.screen, RED, back_rect)
            self.screen.blit(font.render("Назад", True, WHITE), (160, 510))
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if back_rect.collidepoint(event.pos):
                        self.save_settings()
                        self.state = 'menu'
                    elif pygame.Rect(50, 150, 250, 40).collidepoint(event.pos):
                        self.settings['sound'] = not self.settings['sound']
                    elif pygame.Rect(50, 220, 250, 40).collidepoint(event.pos):
                        if self.settings['difficulty'] == 'easy':
                            self.settings['difficulty'] = 'hard'
                        else:
                            self.settings['difficulty'] = 'easy'

    def show_leaderboard(self):
        font = pygame.font.SysFont(None, 28)
        while self.state == 'leaderboard':
            self.screen.fill(BLACK)
            self.screen.blit(font.render("ТАБЛИЦА ЛИДЕРОВ", True, WHITE), (100, 40))
            
            y = 100
            for i, player in enumerate(self.leaderboard[:10]):
                txt = f"{i+1}. {player['name']} — {player['score']} pts"
                self.screen.blit(font.render(txt, True, GREEN), (50, y))
                y += 30
                
            back_rect = pygame.Rect(100, 500, 200, 40)
            pygame.draw.rect(self.screen, RED, back_rect)
            self.screen.blit(font.render("Назад", True, WHITE), (170, 510))
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if back_rect.collidepoint(event.pos):
                        self.state = 'menu'

    def reset_game(self):
        self.score = 0
        self.distance = 0
        self.coins = 0
        self.speed = 5
        self.player_x = WIDTH // 2 - 25
        self.player_y = HEIGHT - 100

    def play_game(self):
        running = True
        font = pygame.font.SysFont(None, 24)
        
        while running:
            self.screen.fill(BLACK)
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                    
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] and self.player_x > 50:
                self.player_x -= self.speed
            if keys[pygame.K_RIGHT] and self.player_x < WIDTH - 100:
                self.player_x += self.speed
                
            pygame.draw.rect(self.screen, RED, (self.player_x, self.player_y, 40, 50))
            
            self.screen.blit(font.render(f"Очки: {self.score}", True, WHITE), (10, 10))
            self.screen.blit(font.render(f"Дистанция: {self.distance} м", True, WHITE), (10, 30))
            
            self.distance += 1
            if self.distance % 50 == 0:
                self.score += 10
            
            pygame.display.flip()
            self.clock.tick(FPS)
            
            if self.distance > 500:
                self.save_score()
                self.state = 'game_over'
                running = False

    def show_game_over(self):
        font = pygame.font.SysFont(None, 36)
        while self.state == 'game_over':
            self.screen.fill(BLACK)
            self.screen.blit(font.render("ИГРА ОКОНЧЕНА!", True, RED), (100, 150))
            self.screen.blit(font.render(f"Итоговый счет: {self.score}", True, WHITE), (100, 220))
            
            restart_rect = pygame.Rect(100, 350, 200, 45)
            menu_rect = pygame.Rect(100, 410, 200, 45)
            
            pygame.draw.rect(self.screen, GREEN, restart_rect)
            pygame.draw.rect(self.screen, BLUE, menu_rect)
            
            self.screen.blit(font.render("Еще раз", True, WHITE), (135, 360))
            self.screen.blit(font.render("Меню", True, WHITE), (150, 420))
            
            pygame.display.flip()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if restart_rect.collidepoint(event.pos):
                        self.state = 'game'
                        self.reset_game()
                    if menu_rect.collidepoint(event.pos):
                        self.state = 'menu'

if __name__ == "__main__":
    game = Game()
    game.run()