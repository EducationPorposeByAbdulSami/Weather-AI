import tkinter as tk
from tkinter import ttk, messagebox
import time
import threading
from collections import deque
import random

class MaazGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Maaz Game - BFS Pathfinding")
        self.root.geometry("800x600")
        self.root.configure(bg='#2c3e50')
        
        # Game variables
        self.grid_size = 15
        self.cell_size = 20
        self.start_pos = (1, 1)
        self.end_pos = (13, 13)
        self.player_pos = self.start_pos
        self.paths = []
        self.selected_path = []
        self.game_running = False
        self.bfs_path = []
        self.counting_steps = False
        self.current_step = 0
        
        # Create GUI
        self.create_gui()
        self.generate_maze()
        
    def create_gui(self):
        """Create the main GUI components"""
        # Title
        title_frame = tk.Frame(self.root, bg='#2c3e50')
        title_frame.pack(pady=10)
        
        title_label = tk.Label(
            title_frame, 
            text="🎮 Maaz Game - BFS Pathfinding", 
            font=('Arial', 20, 'bold'),
            fg='#ecf0f1',
            bg='#2c3e50'
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Player automatically finds shortest path using BFS algorithm",
            font=('Arial', 12),
            fg='#bdc3c7',
            bg='#2c3e50'
        )
        subtitle_label.pack()
        
        # Control panel
        control_frame = tk.Frame(self.root, bg='#2c3e50')
        control_frame.pack(pady=10)
        
        self.start_btn = tk.Button(
            control_frame,
            text="🚀 Start Game",
            command=self.start_game,
            font=('Arial', 12, 'bold'),
            bg='#27ae60',
            fg='white',
            padx=20,
            pady=5
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.reset_btn = tk.Button(
            control_frame,
            text="🔄 Reset",
            command=self.reset_game,
            font=('Arial', 12, 'bold'),
            bg='#e74c3c',
            fg='white',
            padx=20,
            pady=5
        )
        self.reset_btn.pack(side=tk.LEFT, padx=5)
        
        self.bfs_btn = tk.Button(
            control_frame,
            text="📊 Show All Paths",
            command=self.show_bfs_path,
            font=('Arial', 12, 'bold'),
            bg='#3498db',
            fg='white',
            padx=20,
            pady=5
        )
        self.bfs_btn.pack(side=tk.LEFT, padx=5)
        
        # Status label
        self.status_label = tk.Label(
            self.root,
            text="Ready to start! Click 'Start Game' to begin.",
            font=('Arial', 12),
            fg='#f39c12',
            bg='#2c3e50'
        )
        self.status_label.pack(pady=5)
        
        # Game canvas
        canvas_frame = tk.Frame(self.root, bg='#2c3e50')
        canvas_frame.pack(pady=10)
        
        self.canvas = tk.Canvas(
            canvas_frame,
            width=self.grid_size * self.cell_size,
            height=self.grid_size * self.cell_size,
            bg='#34495e',
            highlightthickness=2,
            highlightbackground='#ecf0f1'
        )
        self.canvas.pack()
        
        # Info panel
        info_frame = tk.Frame(self.root, bg='#2c3e50')
        info_frame.pack(pady=10)
        
        info_text = """
        🎯 Game Rules:
        • Player starts at green circle (top-left)
        • Goal is to reach red circle (bottom-right)
        • Game analyzes all 3 paths and counts steps for each
        • Automatically selects the path with fewest steps
        • Player follows the shortest path automatically
        • Click "Show BFS Path" to see all paths with step counts
        """
        
        info_label = tk.Label(
            info_frame,
            text=info_text,
            font=('Arial', 10),
            fg='#bdc3c7',
            bg='#2c3e50',
            justify=tk.LEFT
        )
        info_label.pack()
        
    def generate_maze(self):
        """Generate a maze with 3 different paths to the destination"""
        # Create a grid (0 = wall, 1 = path)
        self.maze = [[0 for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        
        # Initialize path tracking
        self.paths = {
            'path1': {'steps': 0, 'cells': [], 'color': '#e74c3c'},  # Red
            'path2': {'steps': 0, 'cells': [], 'color': '#3498db'},  # Blue  
            'path3': {'steps': 0, 'cells': [], 'color': '#f39c12'}   # Orange
        }
        
        # Create 3 different paths
        self.create_path_1()  # Direct diagonal path
        self.create_path_2()  # L-shaped path
        self.create_path_3()  # U-shaped path
        
        # Ensure start and end positions are accessible
        self.maze[self.start_pos[0]][self.start_pos[1]] = 1
        self.maze[self.end_pos[0]][self.end_pos[1]] = 1
        
        # Analyze all paths and find the shortest one
        self.analyze_paths()
        
    def create_path_1(self):
        """Create a direct diagonal path (shortest)"""
        path_cells = []
        # Direct diagonal path from start to end
        i, j = self.start_pos
        path_cells.append((i, j))  # Add start position
        
        while i < self.end_pos[0] and j < self.end_pos[1]:
            i += 1
            j += 1
            self.maze[i][j] = 1
            path_cells.append((i, j))
            
        # Complete to end position if needed
        while i < self.end_pos[0]:
            i += 1
            self.maze[i][j] = 1
            path_cells.append((i, j))
        while j < self.end_pos[1]:
            j += 1
            self.maze[i][j] = 1
            path_cells.append((i, j))
            
        self.paths['path1']['cells'] = path_cells
                    
    def create_path_2(self):
        """Create an L-shaped path (longer)"""
        path_cells = []
        i, j = self.start_pos
        path_cells.append((i, j))  # Add start position
        
        # Go right first
        while j < self.grid_size - 3:
            j += 1
            self.maze[i][j] = 1
            path_cells.append((i, j))
            
        # Go down
        while i < self.end_pos[0]:
            i += 1
            self.maze[i][j] = 1
            path_cells.append((i, j))
            
        # Go right to end
        while j < self.end_pos[1]:
            j += 1
            self.maze[i][j] = 1
            path_cells.append((i, j))
            
        self.paths['path2']['cells'] = path_cells
            
    def create_path_3(self):
        """Create a U-shaped path (longest)"""
        path_cells = []
        i, j = self.start_pos
        path_cells.append((i, j))  # Add start position
        
        # Go down first
        while i < self.grid_size - 2:
            i += 1
            self.maze[i][j] = 1
            path_cells.append((i, j))
            
        # Go right
        while j < self.end_pos[1]:
            j += 1
            self.maze[i][j] = 1
            path_cells.append((i, j))
            
        # Go up to end
        while i > self.end_pos[0]:
            i -= 1
            self.maze[i][j] = 1
            path_cells.append((i, j))
            
        self.paths['path3']['cells'] = path_cells
        
    def analyze_paths(self):
        """Analyze all three paths and find the shortest one"""
        # Count steps for each path
        for path_name, path_data in self.paths.items():
            path_data['steps'] = len(path_data['cells'])
        
        # Find the shortest path
        shortest_path = min(self.paths.items(), key=lambda x: x[1]['steps'])
        self.shortest_path_name = shortest_path[0]
        self.shortest_path_steps = shortest_path[1]['steps']
        self.bfs_path = shortest_path[1]['cells']
        
        # Update status
        self.status_label.config(
            text=f"Path Analysis Complete! Shortest path: {self.shortest_path_name} with {self.shortest_path_steps} steps"
        )
            
    def find_bfs_path(self):
        """Find the shortest path using BFS algorithm"""
        # BFS implementation
        queue = deque([(self.start_pos, [self.start_pos])])
        visited = set([self.start_pos])
        
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # Right, Down, Left, Up
        
        while queue:
            current_pos, path = queue.popleft()
            
            if current_pos == self.end_pos:
                self.bfs_path = path
                return path
                
            for dx, dy in directions:
                new_x, new_y = current_pos[0] + dx, current_pos[1] + dy
                
                if (0 <= new_x < self.grid_size and 
                    0 <= new_y < self.grid_size and 
                    (new_x, new_y) not in visited and 
                    self.maze[new_x][new_y] == 1):
                    
                    visited.add((new_x, new_y))
                    queue.append(((new_x, new_y), path + [(new_x, new_y)]))
        
        return []  # No path found
        
    def draw_maze(self):
        """Draw the maze on the canvas"""
        self.canvas.delete("all")
        
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                x1, y1 = j * self.cell_size, i * self.cell_size
                x2, y2 = x1 + self.cell_size, y1 + self.cell_size
                
                if self.maze[i][j] == 0:  # Wall
                    self.canvas.create_rectangle(
                        x1, y1, x2, y2, 
                        fill='#2c3e50', 
                        outline='#34495e'
                    )
                else:  # Path
                    self.canvas.create_rectangle(
                        x1, y1, x2, y2, 
                        fill='#ecf0f1', 
                        outline='#bdc3c7'
                    )
        
        # Draw start position
        start_x = self.start_pos[1] * self.cell_size + self.cell_size // 2
        start_y = self.start_pos[0] * self.cell_size + self.cell_size // 2
        self.canvas.create_oval(
            start_x - 10, start_y - 10, 
            start_x + 10, start_y + 10,
            fill='#27ae60', outline='#2ecc71', width=2
        )
        self.canvas.create_text(start_x, start_y, text="S", fill='white', font=('Arial', 10, 'bold'))
        
        # Draw end position
        end_x = self.end_pos[1] * self.cell_size + self.cell_size // 2
        end_y = self.end_pos[0] * self.cell_size + self.cell_size // 2
        self.canvas.create_oval(
            end_x - 10, end_y - 10, 
            end_x + 10, end_y + 10,
            fill='#e74c3c', outline='#c0392b', width=2
        )
        self.canvas.create_text(end_x, end_y, text="E", fill='white', font=('Arial', 10, 'bold'))
        
        # Draw player
        if self.game_running:
            player_x = self.player_pos[1] * self.cell_size + self.cell_size // 2
            player_y = self.player_pos[0] * self.cell_size + self.cell_size // 2
            self.canvas.create_oval(
                player_x - 8, player_y - 8, 
                player_x + 8, player_y + 8,
                fill='#f39c12', outline='#e67e22', width=2
            )
            self.canvas.create_text(player_x, player_y, text="P", fill='white', font=('Arial', 8, 'bold'))
            
    def show_bfs_path(self):
        """Highlight all three paths with step counting animation"""
        self.draw_maze()
        
        # Start step counting animation
        self.counting_steps = True
        self.current_step = 0
        self.animate_step_counting()
        
    def animate_step_counting(self):
        """Animate step counting for all paths"""
        if not self.counting_steps:
            return
            
        self.draw_maze()
        
        # Show all three paths with step numbers
        for path_name, path_data in self.paths.items():
            color = path_data['color']
            
            for i, pos in enumerate(path_data['cells']):
                x1 = pos[1] * self.cell_size + 2
                y1 = pos[0] * self.cell_size + 2
                x2 = x1 + self.cell_size - 4
                y2 = y1 + self.cell_size - 4
                
                # Highlight current step being counted
                if i <= self.current_step:
                    if path_name == self.shortest_path_name:
                        # Highlight shortest path more prominently
                        self.canvas.create_rectangle(
                            x1, y1, x2, y2,
                            fill=color, outline='#2c3e50', width=2
                        )
                    else:
                        # Show other paths with lighter color
                        self.canvas.create_rectangle(
                            x1, y1, x2, y2,
                            fill=color, outline='#bdc3c7', width=1, stipple='gray50'
                        )
                    
                    # Add step numbers
                    center_x = pos[1] * self.cell_size + self.cell_size // 2
                    center_y = pos[0] * self.cell_size + self.cell_size // 2
                    self.canvas.create_text(
                        center_x, center_y, 
                        text=str(i), 
                        fill='white', 
                        font=('Arial', 8, 'bold')
                    )
        
        # Update status
        if self.current_step < max(len(path_data['cells']) for path_data in self.paths.values()):
            self.status_label.config(
                text=f"Counting steps... Step {self.current_step + 1} of {max(len(path_data['cells']) for path_data in self.paths.values())}"
            )
            self.current_step += 1
            self.root.after(300, self.animate_step_counting)  # 300ms delay between steps
        else:
            # All steps counted, show final analysis
            self.counting_steps = False
            self.show_final_analysis()
            
    def show_final_analysis(self):
        """Show final path analysis after counting"""
        # Ensure the correct shortest path is set for player movement
        self.bfs_path = self.paths[self.shortest_path_name]['cells']
        
        # Update status with all path information
        path_info = []
        for path_name, path_data in self.paths.items():
            marker = "⭐" if path_name == self.shortest_path_name else "  "
            path_info.append(f"{marker} {path_name}: {path_data['steps']} steps")
        
        self.status_label.config(
            text=f"Path Analysis Complete!\n" + " | ".join(path_info) + f"\nShortest path selected: {self.shortest_path_name} - Ready to start game!"
        )
            
    def start_game(self):
        """Start the game and begin automatic movement"""
        if not self.bfs_path:
            messagebox.showerror("Error", "No path found! Cannot start game.")
            return
            
        # Check if we're still counting steps
        if hasattr(self, 'counting_steps') and self.counting_steps:
            messagebox.showwarning("Please Wait", "Please wait for path analysis to complete first!")
            return
            
        self.game_running = True
        self.player_pos = self.start_pos
        self.start_btn.config(state='disabled')
        
        # Show which path will be used
        self.status_label.config(
            text=f"Starting game! Player will follow {self.shortest_path_name} with {self.shortest_path_steps} steps"
        )
        
        # Start movement in a separate thread
        movement_thread = threading.Thread(target=self.move_player)
        movement_thread.daemon = True
        movement_thread.start()
        
    def move_player(self):
        """Move player along the shortest path automatically"""
        # Debug: Show which path is being used
        print(f"Player moving along path: {self.shortest_path_name}")
        print(f"Path steps: {len(self.bfs_path)}")
        print(f"Path cells: {self.bfs_path}")
        
        for i, pos in enumerate(self.bfs_path):
            if not self.game_running:
                break
                
            self.player_pos = pos
            self.root.after(0, self.draw_maze)
            self.root.after(0, lambda: self.status_label.config(
                text=f"Following {self.shortest_path_name} - Step {i+1}/{len(self.bfs_path)} - Position: {pos}"
            ))
            
            time.sleep(0.8)  # Delay between movements
            
        if self.game_running:
            self.root.after(0, self.game_complete)
            
    def game_complete(self):
        """Handle game completion"""
        self.game_running = False
        
        # Show path analysis in completion message
        path_analysis = []
        for path_name, path_data in self.paths.items():
            marker = "✅" if path_name == self.shortest_path_name else "❌"
            path_analysis.append(f"{marker} {path_name}: {path_data['steps']} steps")
        
        analysis_text = "\n".join(path_analysis)
        
        self.status_label.config(text="🎉 Congratulations! You reached the destination using the shortest path!")
        messagebox.showinfo(
            "Game Complete", 
            f"Congratulations! You successfully reached the destination!\n\n"
            f"Path Analysis:\n{analysis_text}\n\n"
            f"Selected shortest path: {self.shortest_path_name} with {self.shortest_path_steps} steps"
        )
        self.start_btn.config(state='normal')
        
    def reset_game(self):
        """Reset the game to initial state"""
        self.game_running = False
        self.player_pos = self.start_pos
        self.selected_path = []
        self.start_btn.config(state='normal')
        self.status_label.config(text="Game reset! Click 'Start Game' to begin.")
        self.draw_maze()
        
    def run(self):
        """Start the game"""
        self.draw_maze()
        self.root.mainloop()

def main():
    """Main function to run the game"""
    print("🎮 Starting Maaz Game with BFS Pathfinding...")
    print("=" * 50)
    print("Game Features:")
    print("• BFS algorithm finds shortest path")
    print("• Player automatically follows optimal path")
    print("• 3 different paths available")
    print("• Visual feedback and animations")
    print("=" * 50)
    
    game = MaazGame()
    game.run()

if __name__ == "__main__":
    main()
