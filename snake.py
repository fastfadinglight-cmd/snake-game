#!/usr/bin/env python3
"""
🐍 Classic Snake Game
A simple snake game using Python curses library
"""

import curses
import random
import time


class SnakeGame:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.height, self.width = stdscr.getmaxyx()
        
        # Game settings
        self.game_height = self.height - 4
        self.game_width = self.width - 4
        self.game_start_x = 2
        self.game_start_y = 2
        
        # Snake settings
        self.snake = []
        self.snake_dir = (0, 1)  # (dy, dx)
        self.snake_ch = '●'
        self.snake_color = curses.COLOR_GREEN
        
        # Food settings
        self.food = (0, 0)
        self.food_ch = '🍎'
        
        # Game state
        self.score = 0
        self.game_over = False
        self.paused = False
        self.speed = 0.15  # seconds per frame
        
        # Colors
        curses.start_color()
        curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(2, curses.COLOR_RED, curses.COLOR_BLACK)
        curses.init_pair(3, curses.COLOR_CYAN, curses.COLOR_BLACK)
        curses.init_pair(4, curses.COLOR_YELLOW, curses.COLOR_BLACK)
        
    def init_game(self):
        """Initialize game state"""
        # Start in middle
        start_y = self.game_height // 2
        start_x = self.game_width // 2
        
        # Snake initial body (3 segments)
        self.snake = [
            (start_y, start_x),
            (start_y, start_x - 1),
            (start_y, start_x - 2)
        ]
        
        # Place first food
        self.place_food()
        
    def place_food(self):
        """Place food at random position not occupied by snake"""
        while True:
            food_y = random.randint(1, self.game_height - 2)
            food_x = random.randint(1, self.game_width - 2)
            
            if (food_y, food_x) not in self.snake:
                self.food = (food_y, food_x)
                break
                
    def draw_border(self):
        """Draw game border"""
        # Title
        title = "🐍 SNAKE GAME 🐍"
        title_x = (self.width - len(title)) // 2
        self.stdscr.addstr(0, title_x, title, curses.color_pair(3) | curses.A_BOLD)
        
        # Border
        for x in range(self.game_start_x - 1, self.game_start_x + self.game_width + 1):
            self.stdscr.addstr(self.game_start_y - 1, x, '─', curses.color_pair(3))
            self.stdscr.addstr(self.game_start_y + self.game_height, x, '─', curses.color_pair(3))
            
        for y in range(self.game_start_y - 1, self.game_start_y + self.game_height + 1):
            self.stdscr.addstr(y, self.game_start_x - 1, '│', curses.color_pair(3))
            self.stdscr.addstr(y, self.game_start_x + self.game_width, '│', curses.color_pair(3))
            
        # Corners
        self.stdscr.addstr(self.game_start_y - 1, self.game_start_x - 1, '┌', curses.color_pair(3))
        self.stdscr.addstr(self.game_start_y - 1, self.game_start_x + self.game_width, '┐', curses.color_pair(3))
        self.stdscr.addstr(self.game_start_y + self.game_height, self.game_start_x - 1, '└', curses.color_pair(3))
        self.stdscr.addstr(self.game_start_y + self.game_height, self.game_start_x + self.game_width, '┘', curses.color_pair(3))
        
        # Score
        score_text = f" Score: {self.score} "
        self.stdscr.addstr(self.height - 2, 2, score_text, curses.color_pair(4) | curses.A_REVERSE)
        
        # Controls hint
        controls = "Controls: ↑↓←→ | SPACE: Pause | Q: Quit"
        controls_x = self.width - len(controls) - 2
        self.stdscr.addstr(self.height - 2, controls_x, controls, curses.color_pair(3))
        
    def draw_snake(self):
        """Draw the snake"""
        for i, (y, x) in enumerate(self.snake):
            if i == 0:  # Head
                char = '😺'
            else:
                char = self.snake_ch
            try:
                self.stdscr.addstr(y + self.game_start_y, x + self.game_start_x, 
                                 char, curses.color_pair(1) | curses.A_BOLD)
            except curses.error:
                pass
                
    def draw_food(self):
        """Draw the food"""
        y, x = self.food
        try:
            self.stdscr.addstr(y + self.game_start_y, x + self.game_start_x, 
                             self.food_ch, curses.color_pair(2) | curses.A_BOLD)
        except curses.error:
            pass
            
    def move_snake(self):
        """Move snake one step"""
        head_y, head_x = self.snake[0]
        dy, dx = self.snake_dir
        new_head = (head_y + dy, head_x + dx)
        
        # Check wall collision
        if (new_head[0] <= 0 or new_head[0] >= self.game_height - 1 or
            new_head[1] <= 0 or new_head[1] >= self.game_width - 1):
            self.game_over = True
            return
            
        # Check self collision
        if new_head in self.snake:
            self.game_over = True
            return
            
        # Add new head
        self.snake.insert(0, new_head)
        
        # Check food collision
        if new_head == self.food:
            self.score += 10
            self.place_food()
            # Increase speed slightly
            if self.score % 50 == 0 and self.speed > 0.05:
                self.speed -= 0.01
        else:
            # Remove tail
            self.snake.pop()
            
    def handle_input(self):
        """Handle keyboard input"""
        self.stdscr.nodelay(True)
        key = self.stdscr.getch()
        
        if key == -1:
            return
            
        if key == ord('q') or key == ord('Q'):
            self.game_over = True
        elif key == ord(' '):
            self.paused = not self.paused
        elif key == curses.KEY_UP and self.snake_dir != (1, 0):
            self.snake_dir = (-1, 0)
        elif key == curses.KEY_DOWN and self.snake_dir != (-1, 0):
            self.snake_dir = (1, 0)
        elif key == curses.KEY_LEFT and self.snake_dir != (0, 1):
            self.snake_dir = (0, -1)
        elif key == curses.KEY_RIGHT and self.snake_dir != (0, -1):
            self.snake_dir = (0, 1)
            
    def show_game_over(self):
        """Show game over screen"""
        overlay = curses.newwin(self.height, self.width, 0, 0)
        overlay.clear()
        overlay.bkgd(' ', curses.color_pair(3))
        overlay.attron(curses.color_pair(3))
        overlay.border()
        overlay.attroff(curses.color_pair(3))
        
        msg1 = "GAME OVER!"
        msg2 = f"Final Score: {self.score}"
        msg3 = "Press R to Restart or Q to Quit"
        
        y = self.height // 2 - 2
        overlay.addstr(y, (self.width - len(msg1)) // 2, msg1, curses.color_pair(2) | curses.A_BOLD)
        overlay.addstr(y + 2, (self.width - len(msg2)) // 2, msg2, curses.color_pair(4) | curses.A_BOLD)
        overlay.addstr(y + 4, (self.width - len(msg3)) // 2, msg3, curses.color_pair(3))
        
        overlay.refresh()
        
        while True:
            key = overlay.getch()
            if key == ord('r') or key == ord('R'):
                return 'restart'
            elif key == ord('q') or key == ord('Q'):
                return 'quit'
                
    def run(self):
        """Main game loop"""
        self.init_game()
        
        while not self.game_over:
            # Handle input
            self.handle_input()
            
            if self.paused:
                continue
                
            # Move snake
            self.move_snake()
            
            # Draw everything
            self.stdscr.clear()
            self.draw_border()
            self.draw_food()
            self.draw_snake()
            self.stdscr.refresh()
            
            # Wait
            time.sleep(self.speed)
            
        # Show game over
        result = self.show_game_over()
        return result


def main(stdscr):
    # Hide cursor
    curses.curs_set(0)
    
    # Clear screen
    stdscr.clear()
    
    while True:
        game = SnakeGame(stdscr)
        result = game.run()
        
        if result == 'quit':
            break
        # Else restart
            
    # Goodbye message
    stdscr.clear()
    msg = "Thanks for playing! 👋"
    stdscr.addstr(stdscr.getmaxyx()[0] // 2, (stdscr.getmaxyx()[1] - len(msg)) // 2, msg)
    stdscr.refresh()
    time.sleep(1)


if __name__ == '__main__':
    curses.wrapper(main)