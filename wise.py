import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from collections import deque
import math

class KeyboardVisualizerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Keyboard Navigation Visualizer")
        self.root.geometry("1200x800")
        self.root.configure(bg="#C10B66")
        
        # Variables
        self.grid = []
        self.rows = 0
        self.cols = 0
        self.char_map = {}
        self.canvas = None
        self.cell_size = 60
        self.path_history = []
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.configure(style="Pink.TFrame")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure pink style
        style = ttk.Style()
        style.configure("Pink.TFrame", background="#D37DA8")
        style.configure("Pink.TLabelframe", background="#D37DA8")
        style.configure("Pink.TLabelframe.Label", background="#D37DA8")
        
        # Input frame
        input_frame = ttk.LabelFrame(main_frame, text="Input", padding="10", style="Pink.TLabelframe")
        input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Grid size inputs
        ttk.Label(input_frame, text="Rows:").grid(row=0, column=0, padx=(0, 5))
        self.rows_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.rows_var, width=10).grid(row=0, column=1, padx=(0, 10))
        
        ttk.Label(input_frame, text="Cols:").grid(row=0, column=2, padx=(0, 5))
        self.cols_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.cols_var, width=10).grid(row=0, column=3, padx=(0, 10))
        
        ttk.Button(input_frame, text="Create Grid", command=self.create_grid_input).grid(row=0, column=4, padx=(10, 0))
        
        # Text input
        ttk.Label(input_frame, text="Text to type:").grid(row=1, column=0, padx=(0, 5), pady=(10, 0))
        self.text_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.text_var, width=30).grid(row=1, column=1, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        ttk.Button(input_frame, text="Calculate Path", command=self.calculate_and_visualize).grid(row=1, column=4, padx=(10, 0), pady=(10, 0))
        
        # Canvas frame
        canvas_frame = ttk.LabelFrame(main_frame, text="Keyboard Visualization", padding="10", style="Pink.TLabelframe")
        canvas_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Canvas with scrollbars
        self.setup_canvas(canvas_frame)
        
        # Results frame
        results_frame = ttk.LabelFrame(main_frame, text="Results", padding="10", style="Pink.TLabelframe")
        results_frame.grid(row=2, column=0, sticky=(tk.W, tk.E))
        
        self.result_text = tk.Text(results_frame, height=8, width=80)
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=scrollbar.set)
        
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        canvas_frame.columnconfigure(0, weight=1)
        canvas_frame.rowconfigure(0, weight=1)
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
    
    def setup_canvas(self, parent):
        # Create canvas with scrollbars
        canvas_container = ttk.Frame(parent)
        canvas_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.canvas = tk.Canvas(canvas_container, bg="#D37DA8", width=800, height=400)
        h_scrollbar = ttk.Scrollbar(canvas_container, orient="horizontal", command=self.canvas.xview)
        v_scrollbar = ttk.Scrollbar(canvas_container, orient="vertical", command=self.canvas.yview)
        
        self.canvas.configure(xscrollcommand=h_scrollbar.set, yscrollcommand=v_scrollbar.set)
        
        self.canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        canvas_container.columnconfigure(0, weight=1)
        canvas_container.rowconfigure(0, weight=1)
    
    def create_grid_input(self):
        try:
            self.rows = int(self.rows_var.get())
            self.cols = int(self.cols_var.get())
            
            if self.rows <= 0 or self.cols <= 0:
                messagebox.showerror("Error", "Rows and columns must be positive integers.")
                return
            
            self.grid = []
            for r in range(self.rows):
                row = []
                for c in range(self.cols):
                    char = simpledialog.askstring("Grid Input", f"Enter character for position ({r},{c}):")
                    if char is None:  # User cancelled
                        return
                    row.append(char.strip())
                self.grid.append(row)
            
            self.char_map = self.create_char_position_map(self.grid)
            self.draw_keyboard()
            
        except ValueError:
            messagebox.showerror("Error", "Please enter valid integers for rows and columns.")
    
    def create_char_position_map(self, grid):
        char_map = {}
        for r in range(len(grid)):
            for c in range(len(grid[r])):
                char = grid[r][c]
                if char not in char_map:
                    char_map[char] = []
                char_map[char].append((r, c))
        return char_map
    
    def draw_keyboard(self):
        self.canvas.delete("all")
        
        if not self.grid:
            return
        
        # Calculate canvas size
        canvas_width = self.cols * self.cell_size + 100
        canvas_height = self.rows * self.cell_size + 100
        self.canvas.configure(scrollregion=(0, 0, canvas_width, canvas_height))
        
        # Draw grid
        for r in range(self.rows):
            for c in range(self.cols):
                x1 = c * self.cell_size + 50
                y1 = r * self.cell_size + 50
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                
                # Draw cell
                self.canvas.create_rectangle(x1, y1, x2, y2, outline="black", fill="#4F034F", width=2)
                
                # Draw character
                char = self.grid[r][c]
                self.canvas.create_text(x1 + self.cell_size//2, y1 + self.cell_size//2, 
                                      text=char, font=("Arial", 14, "bold"), fill="white")
    
    def get_next_different_key_coords(self, current_r, current_c, direction):
        """Find next different key in given direction"""
        current_key_char = self.grid[current_r][current_c]
        
        if direction == 'up':
            for r_check in range(current_r - 1, -1, -1):
                if self.grid[r_check][current_c] != current_key_char:
                    return (r_check, current_c)
        elif direction == 'down':
            for r_check in range(current_r + 1, self.rows):
                if self.grid[r_check][current_c] != current_key_char:
                    return (r_check, current_c)
        elif direction == 'left':
            for c_check in range(current_c - 1, -1, -1):
                if self.grid[current_r][c_check] != current_key_char:
                    return (current_r, c_check)
        elif direction == 'right':
            for c_check in range(current_c + 1, self.cols):
                if self.grid[current_r][c_check] != current_key_char:
                    return (current_r, c_check)
        
        return None
    
    def bfs_shortest_path_with_jumps(self, start_coords, target_char):
        """BFS to find shortest path with jump movements"""
        q = deque([(start_coords[0], start_coords[1], 0, [start_coords])])
        visited = set([start_coords])
        
        if self.grid[start_coords[0]][start_coords[1]] == target_char:
            return 0, start_coords, [start_coords]
        
        directions = ['up', 'down', 'left', 'right']
        
        while q:
            curr_r, curr_c, jumps, path = q.popleft()
            
            for direction in directions:
                next_coords = self.get_next_different_key_coords(curr_r, curr_c, direction)
                
                if next_coords and next_coords not in visited:
                    next_r, next_c = next_coords
                    visited.add(next_coords)
                    new_path = path + [next_coords]
                    
                    if self.grid[next_r][next_c] == target_char:
                        return jumps + 1, next_coords, new_path
                    
                    q.append((next_r, next_c, jumps + 1, new_path))
        
        return float('inf'), None, []
    
    def calculate_and_visualize(self):
        if not self.grid:
            messagebox.showerror("Error", "Please create a grid first.")
            return
        
        text_to_type = self.text_var.get().strip()
        if not text_to_type:
            messagebox.showerror("Error", "Please enter text to type.")
            return
        
        # Clear previous results
        self.result_text.delete(1.0, tk.END)
        self.path_history = []
        
        # Calculate path
        total_strokes = 0
        current_pos = (0, 0)
        enter_key_char = '*'
        
        # Check if enter key exists
        if enter_key_char not in self.char_map:
            messagebox.showerror("Error", f"Enter key '{enter_key_char}' not found in grid.")
            return
        
        full_sequence = text_to_type + enter_key_char
        detailed_results = []
        
        for i, target_char in enumerate(full_sequence):
            if target_char not in self.char_map:
                messagebox.showerror("Error", f"Character '{target_char}' not found in grid.")
                return
            
            jumps, reached_coords, path = self.bfs_shortest_path_with_jumps(current_pos, target_char)
            
            if jumps == float('inf'):
                messagebox.showerror("Error", f"Character '{target_char}' unreachable from {current_pos}.")
                return
            
            strokes = jumps + 1
            total_strokes += strokes
            
            # Store path for visualization
            self.path_history.append({
                'char': target_char,
                'path': path,
                'strokes': strokes,
                'from': current_pos,
                'to': reached_coords
            })
            
            detailed_results.append(f"'{target_char}': {jumps} moves + 1 select = {strokes} strokes")
            current_pos = reached_coords
        
        # Display results
        self.result_text.insert(tk.END, f"Text to type: '{text_to_type}'\n")
        self.result_text.insert(tk.END, f"Total minimum strokes: {total_strokes}\n\n")
        self.result_text.insert(tk.END, "Detailed breakdown:\n")
        for result in detailed_results:
            self.result_text.insert(tk.END, result + "\n")
        
        # Visualize path
        self.visualize_path()
    
    def visualize_path(self):
        # Redraw keyboard
        self.draw_keyboard()
        
        if not self.path_history:
            return
        
        # Draw all paths
        for i, path_info in enumerate(self.path_history):
            color = 'red'  # All arrows are red now
            path = path_info['path']
            
            # Draw path arrows
            for j in range(len(path) - 1):
                start_pos = path[j]
                end_pos = path[j + 1]
                
                self.draw_arrow(start_pos, end_pos, color)
            
            # Highlight start position
            start_r, start_c = path[0]
            x = start_c * self.cell_size + 50 + self.cell_size//2
            y = start_r * self.cell_size + 50 + self.cell_size//2
            self.canvas.create_oval(x-8, y-8, x+8, y+8, fill="#03009E", outline='black', width=2)
            
            # Highlight end position
            if len(path) > 1:
                end_r, end_c = path[-1]
                x = end_c * self.cell_size + 50 + self.cell_size//2
                y = end_r * self.cell_size + 50 + self.cell_size//2
                self.canvas.create_oval(x-8, y-8, x+8, y+8, fill="#03009E", outline='black', width=2)
    
    def draw_arrow(self, start_pos, end_pos, color):
        """Draw arrow between two grid positions"""
        start_r, start_c = start_pos
        end_r, end_c = end_pos
        
        # Calculate center points
        start_x = start_c * self.cell_size + 50 + self.cell_size//2
        start_y = start_r * self.cell_size + 50 + self.cell_size//2
        end_x = end_c * self.cell_size + 50 + self.cell_size//2
        end_y = end_r * self.cell_size + 50 + self.cell_size//2
        
        # Draw arrow line
        self.canvas.create_line(start_x, start_y, end_x, end_y, 
                               fill=color, width=3, arrow=tk.LAST, arrowshape=(10, 12, 3))

# Original algorithm functions (keeping the existing logic)
def create_grid(rows, cols):
    grid = []
    print(f"\nPlease enter {rows * cols} elements for your {rows}x{cols} keyboard grid:")
    for r in range(rows):
        row_elements = []
        for c in range(cols):
            element = input(f"Enter element for ({r},{c}): ").strip()
            row_elements.append(element)
        grid.append(row_elements)
    return grid

def create_char_position_map(grid):
    char_map = {}
    for r in range(len(grid)):
        for c in range(len(grid[r])):
            char = grid[r][c]
            if char not in char_map:
                char_map[char] = []
            char_map[char].append((r, c))
    return char_map

def get_next_different_key_coords(current_r, current_c, grid, max_rows, max_cols, direction):
    current_key_char = grid[current_r][current_c]
    
    if direction == 'up':
        for r_check in range(current_r - 1, -1, -1):
            if grid[r_check][current_c] != current_key_char:
                return (r_check, current_c)
    elif direction == 'down':
        for r_check in range(current_r + 1, max_rows):
            if grid[r_check][current_c] != current_key_char:
                return (r_check, current_c)
    elif direction == 'left':
        for c_check in range(current_c - 1, -1, -1):
            if grid[current_r][c_check] != current_key_char:
                return (current_r, c_check)
    elif direction == 'right':
        for c_check in range(current_c + 1, max_cols):
            if grid[current_r][c_check] != current_key_char:
                return (current_r, c_check)
    
    return None

def bfs_shortest_path_with_jumps(start_coords, target_char, grid, char_map, max_rows, max_cols):
    q = deque([(start_coords[0], start_coords[1], 0)])
    visited = set([start_coords])

    if grid[start_coords[0]][start_coords[1]] == target_char:
        return 0, start_coords

    directions = ['up', 'down', 'left', 'right']

    while q:
        curr_r, curr_c, jumps = q.popleft()

        for direction in directions:
            next_coords = get_next_different_key_coords(curr_r, curr_c, grid, max_rows, max_cols, direction)
            
            if next_coords:
                next_r, next_c = next_coords
                
                if next_coords not in visited:
                    visited.add(next_coords)
                    
                    if grid[next_r][next_c] == target_char:
                        return jumps + 1, next_coords

                    q.append((next_r, next_c, jumps + 1))
    
    return float('inf'), None

def calculate_total_strokes(text_to_type, keyboard_grid, char_map, grid_rows, grid_cols,
                            start_position=(0, 0), enter_key_char='*'):
    total_strokes = 0
    current_row, current_col = start_position

    if enter_key_char not in char_map:
        print(f"Error: The '{enter_key_char}' enter key was not found on the keyboard grid.")
        return -1

    full_typing_sequence = text_to_type + enter_key_char

    for i, target_char in enumerate(full_typing_sequence):
        if target_char not in char_map:
            print(f"Error: Character '{target_char}' from the text was not found on the keyboard.")
            return -1

        movement_jumps, reached_coords = bfs_shortest_path_with_jumps(
            (current_row, current_col),
            target_char,
            keyboard_grid,
            char_map,
            grid_rows,
            grid_cols
        )

        if movement_jumps == float('inf'):
            print(f"Error: Character '{target_char}' is unreachable from ({current_row},{current_col}).")
            return -1

        strokes_for_char = movement_jumps + 1
        total_strokes += strokes_for_char
        current_row, current_col = reached_coords

    return total_strokes

# Main execution
if __name__ == "__main__":
    # Ask user whether to use GUI or console
    choice = input("Choose interface: (1) GUI or (2) Console [default: 1]: ").strip()
    
    if choice == '2':
        # Original console version
        try:
            rows_input = int(input("Enter number of rows for the keyboard grid: "))
            cols_input = int(input("Enter number of columns for the keyboard grid: "))

            if rows_input <= 0 or cols_input <= 0:
                print("Rows and columns must be positive integers.")
                exit()

            keyboard_grid = create_grid(rows_input, cols_input)
            keyboard_layout_map = create_char_position_map(keyboard_grid)
            word_to_type = input("\nEnter the string to type: ")
            initial_cursor_position = (0, 0)
            enter_key_char = '*'

            final_strokes_count = calculate_total_strokes(
                word_to_type,
                keyboard_grid,
                keyboard_layout_map,
                rows_input,
                cols_input,
                start_position=initial_cursor_position,
                enter_key_char=enter_key_char
            )

            if final_strokes_count != -1:
                print(f"\nTotal minimal strokes: {final_strokes_count}")
            else:
                print("\nCalculation failed. Please check your input and keyboard layout.")

        except ValueError:
            print("Invalid input. Please enter integers for rows and columns.")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
    else:
        # GUI version
        root = tk.Tk()
        app = KeyboardVisualizerGUI(root)
        root.mainloop()