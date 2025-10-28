import tkinter as tk
from back_end import Wordle 
from PIL import Image, ImageTk
import random

def secretWord(fileName : str) -> str:
    try:
        with open(fileName, 'r') as f:
            words = f.read().splitlines()
        words = [w.strip().upper() for w in words if len(w.strip()) == 5]
        if not words:
            return "ERROR"
        return random.choice(words)
    except FileNotFoundError:
        print(f"LỖI: Không tìm thấy file {fileName}. Đang dùng từ mặc định 'PYTHON'.")
        return "ERROR"

class WordleApp(tk.Tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.colors = {
            'bg': "#FFFFFF",
            'tile_bg': "#d3d6da", 'key_bg': "#d3d6da", 'text': '#000000',
            'border': "#5f5f5f", 'correct': "#4ea146", 'present': "#e2c544",
            'absent': '#878a8c', 'error_text': "#a00101", 'btn_text': '#FFFFFF',
            'highlight_bg': '#a7cde8' 
        }

        self.title("Wordle Game")
        self.geometry("1415x950")
        self.resizable(False, False)
        self.current_frame = None
        self.is_animating = False
        
        bg_color = self.colors['bg']
        
        self.game_mode = None
        
        self.CELL_SIZE = 60
        self.GRID_ROWS = 5
        self.GRID_COLS = 5
        self.PIECE_AREA_START_X = (self.GRID_COLS * self.CELL_SIZE) + 40 
        
        self.puzzle_pieces = []
        self.puzzle_solution_words = []
        self.drag_data = {'x': 0, 'y': 0, 'tag': None, 'rel_x': 0, 'rel_y': 0}
        
        # Danh sách 12 khối
        self.PENTOMINO_SHAPES = {
            'F': [(0, 1), (1, 0), (1, 1), (1, 2), (2, 1)], 'I': [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)],
            'L': [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1)], 'P': [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0)],
            'N': [(0, 1), (1, 1), (2, 0), (2, 1), (3, 0)], 'T': [(0, 0), (0, 1), (0, 2), (1, 1), (2, 1)],
            'U': [(0, 0), (0, 2), (1, 0), (1, 1), (1, 2)], 'V': [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)],
            'W': [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2)], 'X': [(0, 1), (1, 0), (1, 1), (1, 2), (2, 1)],
            'Y': [(0, 0), (1, 0), (2, 0), (3, 0), (1, 1)], 'Z': [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2)]
        }
        
        # *** LOGIC MỚI: Danh sách các khuôn cắt 5x5 ***
        self.TILING_TEMPLATES = [
            { # Khuôn 1 (X, T, P, I, L) - Cái bạn đang dùng
                'template': [
                    ['X', 'X', 'X', 'T', 'T'],
                    ['P', 'X', 'T', 'T', 'T'],
                    ['P', 'X', 'I', 'L', 'L'],
                    ['P', 'P', 'I', 'L', 'L'],
                    ['P', 'P', 'I', 'L', 'L']
                ],
                'pieces': ['X', 'T', 'P', 'I', 'L'] 
            },
            { # Khuôn 2 (F, L, P, N, Y)
                'template': [
                    ['Y', 'F', 'F', 'L', 'L'],
                    ['Y', 'Y', 'F', 'P', 'L'],
                    ['N', 'Y', 'F', 'P', 'L'],
                    ['N', 'N', 'P', 'P', 'L'],
                    ['N', 'N', 'P', 'P', 'Y']
                ],
                 'pieces': ['F', 'L', 'P', 'N', 'Y']
            },
             { # Khuôn 3 (N, P, T, V, X)
                'template': [
                    ['N', 'N', 'P', 'P', 'V'],
                    ['X', 'N', 'T', 'P', 'V'],
                    ['X', 'N', 'T', 'P', 'V'],
                    ['X', 'T', 'T', 'V', 'V'],
                    ['X', 'X', 'T', 'P', 'P']
                 ],
                  'pieces': ['N', 'P', 'T', 'V', 'X']
             },
            { # Khuôn 4 (F, I, L, P, U)
                 'template': [
                     ['F', 'F', 'P', 'P', 'L'],
                     ['I', 'F', 'U', 'P', 'L'],
                     ['I', 'F', 'U', 'P', 'L'],
                     ['I', 'U', 'U', 'L', 'L'],
                     ['I', 'U', 'F', 'F', 'L']
                 ],
                 'pieces': ['F', 'I', 'L', 'P', 'U']
             },
             { # Khuôn 5 (L, P, T, U, Y)
                  'template': [
                      ['L', 'L', 'P', 'P', 'Y'],
                      ['L', 'T', 'U', 'P', 'Y'],
                      ['L', 'T', 'U', 'P', 'Y'],
                      ['L', 'T', 'U', 'Y', 'Y'],
                      ['T', 'T', 'U', 'U', 'P']
                  ],
                  'pieces': ['L', 'P', 'T', 'U', 'Y']
              }
        ]
        
        self.current_tiling_template = None
        self.current_tiling_pieces = []
        self.current_piece_origins = {}
        
        self.home_frame = tk.Frame(self, bg=bg_color)
        self.game_frame = tk.Frame(self, bg=bg_color)

        self.create_home_widgets()
        self.create_game_widgets()
        
        self.show_home_screen()
        self.bind("<Key>", self.handle_key_press)
        
    def create_home_widgets(self):
        bg_color = self.colors['bg']
        title_label = tk.Label(self.home_frame, text = "WORDLE", font=("Helvetica", 48, "bold"), 
                                fg=self.colors['text'], bg=bg_color)
        title_label.pack(pady=(150, 200))
        
        start_button = tk.Button(self.home_frame, text="Start Game", 
                                command=self.start_game, font=("Helvetica", 18, "bold"),
                                bg=self.colors['correct'], fg=self.colors['btn_text'],
                                width=15, height=2, relief="flat")
        start_button.pack(pady=20)
        
        puzzle_mode = tk.Button(self.home_frame, text="Puzzle Mode", 
                                command=self.start_puzzle_mode, font=("Helvetica", 18, "bold"),
                                bg=self.colors['correct'], fg=self.colors['btn_text'],
                                width=15, height=2, relief="flat")
        puzzle_mode.pack(pady = 20)
        

    def create_game_widgets(self):
        self.game_name_label = tk.Label(self.game_frame, text = "WORDLE", font=("Helvetica", 48, "bold"), 
                                fg=self.colors['text'], bg= self.colors['bg'])
        self.game_name_label.pack(pady=(20, 0))

        self.notification_label = tk.Label(self.game_frame, text="", font=("Helvetica", 16, "bold"))
        self.notification_label.config(bg=self.colors['bg'])
        self.notification_label.pack(pady=10)

        self.shake_container = tk.Frame(self.game_frame, bg=self.colors['bg'])
        self.grid_frame = tk.Frame(self.shake_container, bg=self.colors['bg'])
        self.grid_frame.pack()
        
        self.tiles = []
        for i in range(6):
            row_tiles = []
            for j in range(5):
                tile = tk.Label(self.grid_frame, text="", width=4, height=2,
                                bg=self.colors['tile_bg'], fg=self.colors['text'],
                                font=("Helvetica", 24, "bold"), relief="solid", borderwidth=2)
                tile.grid(row=i, column=j, padx=5, pady=5)
                row_tiles.append(tile)
            self.tiles.append(row_tiles)
        
        self.puzzle_container = tk.Frame(self.game_frame, bg=self.colors['bg'])
        
        canvas_width = self.PIECE_AREA_START_X + (self.CELL_SIZE * 8)
        canvas_height = self.GRID_ROWS * self.CELL_SIZE + 2
        
        self.puzzle_canvas = tk.Canvas(self.puzzle_container,
                                       width=canvas_width,
                                       height=canvas_height,
                                       bg=self.colors['bg'],
                                       relief="solid", borderwidth=2)
        self.puzzle_canvas.pack(pady=20)
        
        self.puzzle_canvas.tag_bind('piece_all', '<Button-1>', self.on_piece_press)
        self.puzzle_canvas.tag_bind('piece_all', '<B1-Motion>', self.on_piece_drag)
        self.puzzle_canvas.tag_bind('piece_all', '<ButtonRelease-1>', self.on_piece_drop)

        self.create_virtual_keyboard()
        
        self.main_menu_button = tk.Button(self.game_frame, text="Main Menu", 
                                        command=self.show_home_screen, bg=self.colors['present'], fg=self.colors['bg'],
                                        font=("Helvetica", 14), relief="flat", width=15, height=2)
        
        self.play_again_button = tk.Button(self.game_frame, text="Play Again", 
                                        command=self.new_game, bg=self.colors['correct'], fg=self.colors['btn_text'],
                                        font=("Helvetica", 14), relief="flat", width=15, height=2)
        
        self.puzzle_reset_button = tk.Button(self.game_frame, text="Reset Puzzle", 
                                        command=self.new_game_puzzle_mode, bg=self.colors['absent'], fg=self.colors['btn_text'],
                                        font=("Helvetica", 14), relief="flat", width=15, height=2)

    
    def start_game(self):
        self.game_mode = 'normal'
        self.show_game_screen()
        self.new_game()
        
    def start_puzzle_mode(self):
        self.game_mode = 'puzzle'
        self.show_game_screen()
        self.new_game_puzzle_mode()

    def show_home_screen(self):
        self.game_frame.pack_forget()
        self.home_frame.pack(fill="both", expand=True)

    def show_game_screen(self):
        self.home_frame.pack_forget()
        
        self.shake_container.pack_forget()
        self.puzzle_container.pack_forget()
        self.play_again_button.pack_forget() 
        self.main_menu_button.pack_forget()
        self.keyboard_frame.pack_forget()
        self.puzzle_reset_button.pack_forget()

        if self.game_mode == 'normal':
            self.shake_container.pack(pady=10)
            self.keyboard_frame.pack(side="bottom", pady=20) 
            self.play_again_button.config(command=self.new_game, text="Play Again")
        elif self.game_mode == 'puzzle':
            self.puzzle_container.pack(pady=10, fill="both", expand=True)
            self.play_again_button.config(command=self.check_puzzle_win_canvas, text="Check Answer")
            self.play_again_button.pack(side="left", padx=10, pady=10)
            self.puzzle_reset_button.pack(side="left", padx=10, pady=10)
            
        self.main_menu_button.pack(side="right", padx=10, pady = 10)
        self.game_frame.pack(fill="both", expand=True)
        
    def new_game(self):
        secret = secretWord("output_words.txt")
        self.game = Wordle(secret) 
        self.current_row, self.current_col, self.current_guess = 0, 0, ""
        self.update_grid_normal() 
        self.hide_notification()
        self.play_again_button.pack_forget()
        self.reset_keyboard_colors()
    
    def get_5_puzzle_words(self):
        try:
            with open("output_words.txt", 'r') as f:
                words = f.read().splitlines()
            words_5_letters = [w.strip().upper() for w in words if len(w.strip()) == 5]
            if len(words_5_letters) < 5:
                return ["APPLE", "BREAD", "CRANE", "DRINK", "EAGLE"] 
            random.shuffle(words_5_letters)
            return words_5_letters[:5]
        except Exception as e:
            print(f"Lỗi đọc file từ: {e}")
            return ["APPLE", "BREAD", "CRANE", "DRINK", "EAGLE"]

    def new_game_puzzle_mode(self):
        self.hide_notification()
        self.puzzle_pieces.clear()
        self.puzzle_canvas.delete('all')
        
        # *** THAY ĐỔI: Chọn khuôn ngẫu nhiên ***
        chosen_template_data = random.choice(self.TILING_TEMPLATES)
        self.current_tiling_template = chosen_template_data['template']
        self.current_tiling_pieces = chosen_template_data['pieces']
        
        # *** THAY ĐỔI: Tính toán vị trí gốc động ***
        self.current_piece_origins = {}
        found_origins = {key: False for key in self.current_tiling_pieces}
        for r in range(5):
            for c in range(5):
                key = self.current_tiling_template[r][c]
                if not found_origins[key]:
                    self.current_piece_origins[key] = (r, c)
                    found_origins[key] = True

        # Vẽ lưới Answer (không đổi)
        self.draw_answer_grid()
        
        # 1. Tạo ma trận đáp án (solution_grid) (không đổi)
        self.puzzle_solution_words = self.get_5_puzzle_words()
        solution_grid = [list(word) for word in self.puzzle_solution_words]
        
        # 2. Dùng khuôn ĐÃ CHỌN để "cắt" ma trận
        piece_letters = {key: [] for key in self.current_tiling_pieces}
        piece_shape_coords = {key: [] for key in self.current_tiling_pieces}

        for r in range(5):
            for c in range(5):
                piece_key = self.current_tiling_template[r][c] # Dùng khuôn hiện tại
                letter = solution_grid[r][c]
                
                piece_letters[piece_key].append(letter)
                
                # Tính hình dạng tương đối dùng vị trí gốc ĐÃ TÍNH
                origin_r, origin_c = self.current_piece_origins[piece_key] 
                rel_r, rel_c = r - origin_r, c - origin_c
                piece_shape_coords[piece_key].append((rel_r, rel_c))

        canvas_width = int(self.puzzle_canvas.cget("width"))
        canvas_height = int(self.puzzle_canvas.cget("height"))

        # 3. Tạo 5 mảnh ghép (không đổi nhiều)
        for i, key in enumerate(self.current_tiling_pieces): # Dùng 5 khối của khuôn hiện tại
            piece_tag = f'piece_{i}'
            shape = piece_shape_coords[key]
            
            # Tính vị trí ngẫu nhiên (không đổi)
            max_shape_width = max(c for r, c in shape) + 1
            max_shape_height = max(r for r, c in shape) + 1
            start_x = random.randint(
                self.PIECE_AREA_START_X, 
                max(self.PIECE_AREA_START_X + 1, canvas_width - max_shape_width * self.CELL_SIZE - 10)
            )
            start_y = random.randint(
                10, 
                max(11, canvas_height - max_shape_height * self.CELL_SIZE - 10)
            )
            
            piece_data = {
                'tag': piece_tag,
                'letters': piece_letters[key], 
                'shape': shape,               
                'original_x': start_x,
                'original_y': start_y,
                'snapped_row_col': None,
                'key': key # Lưu tên khối (không đổi)
            }
            self.puzzle_pieces.append(piece_data)
            
            # 4. Vẽ mảnh ghép (không đổi)
            self.draw_single_piece(piece_data)

    def draw_answer_grid(self):
        for r in range(self.GRID_ROWS):
            for c in range(self.GRID_COLS):
                x1 = c * self.CELL_SIZE
                y1 = r * self.CELL_SIZE
                x2 = x1 + self.CELL_SIZE
                y2 = y1 + self.CELL_SIZE
                self.puzzle_canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=self.colors['tile_bg'], outline=self.colors['border']
                )
        self.puzzle_canvas.create_line(
            self.PIECE_AREA_START_X - 20, 0, 
            self.PIECE_AREA_START_X - 20, self.GRID_ROWS * self.CELL_SIZE,
            width=2, fill=self.colors['absent']
        )
        
    def draw_single_piece(self, piece_data):
        letters = piece_data['letters']
        tag = piece_data['tag']
        start_x = piece_data['original_x']
        start_y = piece_data['original_y']
        
        for i, (r, c) in enumerate(piece_data['shape']):
            x1 = start_x + c * self.CELL_SIZE
            y1 = start_y + r * self.CELL_SIZE
            x2 = x1 + self.CELL_SIZE
            y2 = y1 + self.CELL_SIZE
            
            self.puzzle_canvas.create_rectangle(
                x1, y1, x2, y2, fill=self.colors['present'], 
                outline=self.colors['border'], width=2,
                tags=(tag, 'piece_all')
            )
            self.puzzle_canvas.create_text(
                x1 + self.CELL_SIZE // 2, y1 + self.CELL_SIZE // 2,
                text=letters[i], font=("Helvetica", 24, "bold"),
                fill=self.colors['text'], tags=(tag, 'piece_all')
            )

    def on_piece_press(self, event):
        try:
            item_id = self.puzzle_canvas.find_withtag('current')[0]
            self.drag_data['tag'] = self.puzzle_canvas.gettags(item_id)[0]
        except IndexError:
            self.drag_data['tag'] = None
            return 
        
        x1, y1, x2, y2 = self.puzzle_canvas.bbox(self.drag_data['tag'])
        
        self.drag_data['rel_x'] = event.x - x1
        self.drag_data['rel_y'] = event.y - y1
        
        self.puzzle_canvas.tag_raise(self.drag_data['tag'])

    def on_piece_drag(self, event):
        tag = self.drag_data['tag']
        if not tag: return
        
        new_x1 = event.x - self.drag_data['rel_x']
        new_y1 = event.y - self.drag_data['rel_y']
        
        x1, y1, x2, y2 = self.puzzle_canvas.bbox(tag)
        
        dx = new_x1 - x1
        dy = new_y1 - y1
        
        self.puzzle_canvas.move(tag, dx, dy)

    def on_piece_drop(self, event):
        tag = self.drag_data['tag']
        if not tag: return
        
        try:
            piece_info = next(p for p in self.puzzle_pieces if p['tag'] == tag)
        except StopIteration:
            return # Không tìm thấy mảnh ghép

        # 1. Lấy hình dạng và bbox hiện tại
        shape = piece_info['shape']
        x1_bbox, y1_bbox, x2_bbox, y2_bbox = self.puzzle_canvas.bbox(tag)
        
        # 2. Tìm tọa độ (r, c) nhỏ nhất (offset của bbox)
        min_r_offset = min(r for r, c in shape)
        min_c_offset = min(c for r, c in shape)
        
        # 3. Tính toán vị trí pixel (x, y) của ô GỐC (0,0)
        #    (Không phải là vị trí của bbox)
        origin_x = x1_bbox - (min_c_offset * self.CELL_SIZE)
        origin_y = y1_bbox - (min_r_offset * self.CELL_SIZE)
        
        # 4. Kiểm tra xem ô GỐC nằm ở khu vực nào
        #    (Dùng tâm của ô gốc để quyết định)
        origin_center_x = origin_x + (self.CELL_SIZE / 2)
        
        if origin_center_x < self.PIECE_AREA_START_X:
            # --- THẢ VÀO LƯỚI ---
            
            # 5. Tính (hàng, cột) dính dựa trên vị trí ô GỐC
            grid_col = int((origin_x + self.CELL_SIZE / 2) // self.CELL_SIZE)
            grid_row = int((origin_y + self.CELL_SIZE / 2) // self.CELL_SIZE)

            # 6. Tọa độ pixel (x,y) đích của ô GỐC
            target_x = grid_col * self.CELL_SIZE
            target_y = grid_row * self.CELL_SIZE
            
            # 7. Tính delta để di chuyển từ vị trí GỐC CŨ sang GỐC MỚI
            dx = target_x - origin_x
            dy = target_y - origin_y
            
            self.puzzle_canvas.move(tag, dx, dy)
            
            # 8. Lưu vị trí (hàng, cột) của ô GỐC
            piece_info['snapped_row_col'] = (grid_row, grid_col)
            
        else:
            # --- TRẢ VỀ VỊ TRÍ CŨ ---
            # 5. Tính delta để di chuyển từ GỐC CŨ về original
            dx = piece_info['original_x'] - origin_x
            dy = piece_info['original_y'] - origin_y
            
            self.puzzle_canvas.move(tag, dx, dy)
            
            # 6. Xóa trạng thái "dính"
            piece_info['snapped_row_col'] = None

        # Reset drag_data
        self.drag_data['tag'] = None

    def check_puzzle_win_canvas(self):
        # 1. Tạo lưới ảo (không đổi)
        virtual_grid = [["" for _ in range(self.GRID_COLS)] for _ in range(self.GRID_ROWS)]
        
        if len(self.puzzle_pieces) == 0: return 
            
        for piece in self.puzzle_pieces:
            if piece['snapped_row_col'] is None:
                self.show_notification("Please place all pieces!", color=self.colors['error_text'])
                return

            base_row, base_col = piece['snapped_row_col']
            shape = piece['shape']
            key = piece['key'] 
            
            # 2. "Vẽ" lên lưới ảo (không đổi)
            for (r_offset, c_offset) in shape:
                r = base_row + r_offset
                c = base_col + c_offset
                
                if not (0 <= r < self.GRID_ROWS and 0 <= c < self.GRID_COLS):
                    self.show_notification("A piece is outside the board!", color=self.colors['error_text'])
                    return
                if virtual_grid[r][c] != "":
                    self.show_notification("Pieces are overlapping!", color=self.colors['error_text'])
                    return
                virtual_grid[r][c] = key

        # *** THAY ĐỔI: So sánh với khuôn hiện tại ***
        # 3. So sánh lưới ảo với khuôn mẫu ĐÃ CHỌN
        if virtual_grid == self.current_tiling_template: 
            self.show_notification("You Won!", color=self.colors['correct'], duration=5000)
            for piece in self.puzzle_pieces:
                self.puzzle_canvas.itemconfig(piece['tag'], fill=self.colors['correct'])
            
            solution_text = "Words: " + ", ".join(self.puzzle_solution_words)
            self.after(500, lambda: self.show_notification(solution_text, color=self.colors['correct'], duration=5000))
        else:
            self.show_notification("Incorrect. Keep trying!", color=self.colors['error_text'], duration=5000)

    def submit_guess(self):
        if self.game_mode == 'normal': self.submit_guess_normal()
    def add_to_guess(self, letter):
        if self.game_mode == 'normal': self.add_letter_normal(letter)
    def delete_from_guess(self):
        if self.game_mode == 'normal': self.delete_letter_normal()

    def submit_guess_normal(self):
        if self.game.game_over or self.is_animating: return
        if len(self.current_guess) != 5:
            self.show_notification("Your word must have 5 letters!", color=self.colors['error_text'])
            self.shake_grid(); return
            
        feedback = self.game.check_guess(self.current_guess)
        self.animate_flip_row_normal(self.current_row, feedback)
        self.current_row += 1; self.current_col = 0; self.current_guess = ""

    def animate_flip_row_normal(self, row_index, feedback):
        self.is_animating = True
        for col_index, tile_feedback in enumerate(feedback):
            tile = self.tiles[row_index][col_index]
            self.after(col_index * 200, lambda t=tile, fb=tile_feedback: self.flip_tile(t, fb))
        self.after(len(feedback) * 200 + 200, self.check_game_over_state_normal)

    def flip_tile(self, tile, feedback):
        tile.config(text="", bg=self.colors['border'])
        def reveal():
            tile.config(text=feedback['letter'], 
                        bg=self.colors[feedback['status']], 
                        fg=self.colors['btn_text'])
        self.after(100, reveal)
        
    def check_game_over_state_normal(self):
        self.is_animating = False
        self.update_keyboard_colors(self.game.guesses[-1])
        if self.game.game_over:
            if self.game.win:
                self.show_notification("You won!", duration=5000, color=self.colors['correct'])
            else:
                self.show_notification(f"Secret word: {self.game.secret.upper()}", duration=5000)
            
            self.keyboard_frame.pack_forget()
            self.main_menu_button.pack_forget()
            self.play_again_button.config(command=self.new_game, text="Play Again")
            self.play_again_button.pack(side="left", padx=10, pady = 10) 
            self.main_menu_button.pack(side="right", padx=10, pady = 10)

    def handle_key_press(self, event):
        if self.home_frame.winfo_ismapped() or self.game_mode == 'puzzle' or self.is_animating:
            return
        key = event.keysym
        if key == 'Return': self.submit_guess()
        elif key == 'Delete' or key == "BackSpace": self.delete_from_guess()
        elif len(key) == 1 and 'a' <= key.lower() <= 'z': self.add_to_guess(key)
            
    def add_letter_normal(self, letter):
        if self.game.game_over or self.current_col >= 5 or self.is_animating: return
        self.current_guess += letter.lower()
        self.tiles[self.current_row][self.current_col].config(text=letter.upper())
        self.current_col += 1
        
    def delete_letter_normal(self):
        if self.game.game_over or self.current_col <= 0 or self.is_animating: return
        self.current_col -= 1
        self.current_guess = self.current_guess[:-1]
        self.tiles[self.current_row][self.current_col].config(text="")

    def update_grid_normal(self):
        for i, row in enumerate(self.tiles):
            for j, tile in enumerate(row):
                if i < len(self.game.guesses):
                    feedback = self.game.guesses[i][j]
                    tile.config(text=feedback['letter'], bg=self.colors[feedback['status']], fg=self.colors['btn_text'])
                else:
                    tile.config(text="", bg=self.colors['tile_bg'], fg=self.colors['text'])

    def create_virtual_keyboard(self):
        self.keyboard_frame = tk.Frame(self.game_frame, bg=self.colors['bg'])
        self.key_buttons = {}
        key_layout = ["q w e r t y u i o p", "a s d f g h j k l", "Enter z x c v b n m Delete"]
        for row_layout in key_layout:
            row_frame = tk.Frame(self.keyboard_frame, bg=self.colors['bg'])
            row_frame.pack()
            for key in row_layout.split():
                cmd = self.submit_guess if key == 'Enter' else self.delete_from_guess
                w = 8 if len(key) > 1 else 4
                if len(key) == 1: cmd = lambda k=key: self.add_to_guess(k)
                
                button = tk.Button(row_frame, text=key.upper(), width=w, height=2,
                                bg=self.colors['bg'], fg=self.colors['text'],
                                font=("Helvetica", 10, "bold"), command=cmd)
                button.pack(side="left", padx=4, pady=4)
                if len(key) == 1: self.key_buttons[key] = button

    def update_keyboard_colors(self, feedback):
        for item in feedback:
            key, status = item['letter'].lower(), item['status']
            button = self.key_buttons.get(key)
            if not button: continue
            
            current_color = button.cget("background")
            if current_color == self.colors['correct']: continue
            if current_color == self.colors['present'] and status == 'absent': continue
            button.config(bg=self.colors[status])

    def reset_keyboard_colors(self):
        for button in self.key_buttons.values():
            button.config(bg=self.colors['bg'])

    def show_notification(self, message, color=None, duration=2000):
        self.notification_label.config(text=message, fg=color if color else self.colors['text'])
        if hasattr(self, '_notification_timer'):
            self.after_cancel(self._notification_timer)
        self._notification_timer = self.after(duration, self.hide_notification)

    def hide_notification(self):
        self.notification_label.config(text="")
        
    def shake_grid(self, shakes=8, offset=5, delay=50):
        def do_shake(count):
            if count <= 0:
                self.shake_container.pack_configure(padx=0); return
            current_offset = offset if count % 2 == 0 else -offset
            self.shake_container.pack_configure(padx=(current_offset, 0))
            self.after(delay, lambda: do_shake(count - 1))
        do_shake(shakes)