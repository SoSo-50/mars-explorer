import pygame
import random
import sys
from config import *
from logic_engine import MarsLogicEngine


class MarsExplorer:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Mars Explorer")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)

        self.logic = MarsLogicEngine(GRID_SIZE)

        self.robot_pos = (0, 0)
        self.score = 0
        self.moves = 0
        self.game_over = False
        self.path = []
        self.auto_mode = False

        self.generate_world()

    def generate_world(self):
        """Generate random Mars environment"""
        for _ in range(NUM_HOLES):
            while True:
                x, y = random.randint(0, GRID_SIZE-1), random.randint(0, GRID_SIZE-1)
                if (x, y) != (0, 0):
                    self.logic.add_hole(x, y)
                    break

        for _ in range(NUM_OBSTACLES):
            while True:
                x, y = random.randint(0, GRID_SIZE-1), random.randint(0, GRID_SIZE-1)
                if (x, y) != (0, 0) and (x, y) not in self.logic.holes:
                    self.logic.add_obstacle(x, y)
                    break

        for _ in range(NUM_RESOURCES):
            while True:
                x, y = random.randint(0, GRID_SIZE-1), random.randint(0, GRID_SIZE-1)
                if (x, y) not in self.logic.holes and (x, y) not in self.logic.obstacles:
                    self.logic.add_resource(x, y)
                    break

        self.logic.mark_explored(0, 0)

    def draw_grid(self):
        """Draw grid lines"""
        for x in range(GRID_SIZE + 1):
            pygame.draw.line(self.screen, COLOR_GRID,
                           (x * CELL_SIZE, 0),
                           (x * CELL_SIZE, GRID_SIZE * CELL_SIZE), 1)

        for y in range(GRID_SIZE + 1):
            pygame.draw.line(self.screen, COLOR_GRID,
                           (0, y * CELL_SIZE),
                           (GRID_SIZE * CELL_SIZE, y * CELL_SIZE), 1)

    def draw_cell(self, x, y, color):
        """Draw single cell"""
        pygame.draw.rect(self.screen, color,
                        (x * CELL_SIZE + 2, y * CELL_SIZE + 2,
                         CELL_SIZE - 4, CELL_SIZE - 4))

    def draw_world(self):
        """Draw environment"""
        for x, y in self.logic.explored:
            self.draw_cell(x, y, COLOR_EXPLORED)

        for x, y in self.path:
            if (x, y) != self.robot_pos:
                self.draw_cell(x, y, COLOR_PATH)

        for x, y in self.logic.holes:
            self.draw_cell(x, y, COLOR_HOLE)
            pygame.draw.line(self.screen, (255, 255, 255),
                           (x * CELL_SIZE + 5, y * CELL_SIZE + 5),
                           ((x+1) * CELL_SIZE - 5, (y+1) * CELL_SIZE - 5), 2)
            pygame.draw.line(self.screen, (255, 255, 255),
                           ((x+1) * CELL_SIZE - 5, y * CELL_SIZE + 5),
                           (x * CELL_SIZE + 5, (y+1) * CELL_SIZE - 5), 2)

        for x, y in self.logic.obstacles:
            self.draw_cell(x, y, COLOR_OBSTACLE)

        for x, y in self.logic.resources:
            pygame.draw.circle(self.screen, COLOR_RESOURCE,
                             (x * CELL_SIZE + CELL_SIZE // 2,
                              y * CELL_SIZE + CELL_SIZE // 2),
                             CELL_SIZE // 3)

        pygame.draw.circle(self.screen, COLOR_ROBOT,
                         (self.robot_pos[0] * CELL_SIZE + CELL_SIZE // 2,
                          self.robot_pos[1] * CELL_SIZE + CELL_SIZE // 2),
                         CELL_SIZE // 2 - 5)

    def draw_ui(self):
        """Draw user interface"""
        ui_x = GRID_SIZE * CELL_SIZE + 20

        score_text = self.font.render(f"Score: {self.score}", True, COLOR_TEXT)
        self.screen.blit(score_text, (ui_x, 20))

        moves_text = self.small_font.render(f"Moves: {self.moves}", True, COLOR_TEXT)
        self.screen.blit(moves_text, (ui_x, 60))

        resources_text = self.small_font.render(
            f"Resources: {len(self.logic.resources)}", True, COLOR_TEXT)
        self.screen.blit(resources_text, (ui_x, 90))

        help_y = 150
        help_texts = [
            "Controls:",
            "Arrow Keys: Move",
            "SPACE: Auto Mode",
            "R: Restart",
            "ESC: Quit"
        ]

        for i, text in enumerate(help_texts):
            help_surface = self.small_font.render(text, True, COLOR_TEXT)
            self.screen.blit(help_surface, (ui_x, help_y + i * 25))

        if self.auto_mode:
            mode_text = self.small_font.render("AUTO MODE ON", True, (0, 255, 0))
            self.screen.blit(mode_text, (ui_x, 300))

    def move_robot(self, new_pos):
        """Move robot to new position"""
        if self.logic.can_move(self.robot_pos, new_pos):
            self.robot_pos = new_pos
            self.logic.robot_pos = new_pos
            self.logic.mark_explored(new_pos[0], new_pos[1])
            self.moves += 1

            if self.logic.collect_resource(new_pos[0], new_pos[1]):
                self.score += 100

            if self.auto_mode:
                self.path = self.logic.find_path_to_resource(self.robot_pos)

            return True

        return False

    def handle_input(self):
        """Handle user input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

                if event.key == pygame.K_r:
                    self.__init__()
                    return True

                if event.key == pygame.K_SPACE:
                    self.auto_mode = not self.auto_mode
                    if self.auto_mode:
                        self.path = self.logic.find_path_to_resource(self.robot_pos)

                if not self.auto_mode:
                    x, y = self.robot_pos
                    if event.key == pygame.K_UP:
                        self.move_robot((x, y - 1))
                    elif event.key == pygame.K_DOWN:
                        self.move_robot((x, y + 1))
                    elif event.key == pygame.K_LEFT:
                        self.move_robot((x - 1, y))
                    elif event.key == pygame.K_RIGHT:
                        self.move_robot((x + 1, y))

        return True

    def auto_move(self):
        """AI auto movement"""
        if self.path and len(self.path) > 1:
            next_pos = self.path[1]
            if self.move_robot(next_pos):
                self.path = self.path[1:]
        else:
            self.path = self.logic.find_path_to_resource(self.robot_pos)

    def run(self):
        """Main game loop"""
        running = True
        while running:
            self.screen.fill(COLOR_BG)

            running = self.handle_input()

            if self.auto_mode:
                self.auto_move()

            self.draw_grid()
            self.draw_world()
            self.draw_ui()

            if len(self.logic.resources) == 0:
                win_text = self.font.render("YOU WIN!", True, (0, 255, 0))
                self.screen.blit(win_text, (WINDOW_WIDTH // 2 - 100, WINDOW_HEIGHT // 2))

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = MarsExplorer()
    game.run()
