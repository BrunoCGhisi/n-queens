import sys
import time
import tkinter as tk
import pygame 
from random import choice, randint, shuffle
from tkinter import messagebox
from ttkbootstrap.style import Style 

# Importações do ttkbootstrap
import ttkbootstrap as ttk
from ttkbootstrap.dialogs import Messagebox

class ChessChallenge:
    
    RULES = {
        "FULL_DIAGONAL": lambda qr, qc, r, c: abs(qr - r) == abs(qc - c),
        "ADJACENT_DIAGONAL": lambda qr, qc, r, c: qr - 1 <= r <= qr + 1 and qc - 1 <= c <= qc + 1
    }

    def __init__(self, root, size):
        """Inicializa o jogo, a interface gráfica e define as regras."""
        self.size = size  # Tamanho do tabuleiro (N)
        self.root = root
        self.root.title(ChessChallenge.title())

        # Configuração para centralizar a janela na tela
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        window_width = 100 * size
        window_height = 70 * size
        pos_x = (screen_width - window_width) // 2
        pos_y = (screen_height - window_height) // 2 
        
        self.root.geometry(f"{window_width}x{window_height}+{pos_x}+{pos_y}")
        self.root.protocol("WM_DELETE_WINDOW", self.close_check_data)
        self.root.minsize(window_width, window_height)
        
        self.canvas = tk.Canvas(root, width=window_width, height=window_height)
        self.menu_frame = ttk.Frame(root) 

        self.root.iconbitmap("Assets/Images/queen-icon-ico.ico")
       
        # self.MUSIC_FILES = {
        #     "menu": "music/BalatroMainTheme.mp3", 
        #     "game": "music/BalatroBossTheme.mp3" 
        # }
        # self.current_music = None

        # try:
        #     pygame.mixer.init()
        # except pygame.error as e:
        #     print("Erro ao tocar a música: {e}. Música off")
        #     self.MUSIC_FILES = {}

        self.build_menu_widgets()
        self.show_menu()

        self.solution = []  
        self.colors = []   
        self.queens = []   
        self.board = [[None for _ in range(size)] for _ in range(size)] 
        self.start_time = None 

        self.init_board()
        self.update_timer()

    def close_check_data(self):
        """Verifica a intenção de saída do usuário com um diálogo de confirmação."""
        answer = Messagebox.yesno(
            "Você realmente deseja sair do N-Queens?",
            title='Confirmação',
        )
        if answer == "Yes":
            self.root.destroy()
            sys.exit()
        
    # def play_music(self, track_name):
    #     """Tocador de música. -1 -> tocar em loop"""
    #     if track_name not in self.MUSIC_FILES or not self.MUSIC_FILES:
    #         return
        
    #     new_track = self.MUSIC_FILES[track_name]

    #     if self.current_music != new_track:
    #         self.current_music = new_track
        
    #         pygame.mixer.stop()

    #         try:
    #             pygame.mixer.music.load(new_track)
    #             pygame.mixer.music.play(loops=-1) 
    #         except Exception as e:
    #             print(f"Não foi possível carregar ou tocar a música {new_track}: {e}")
    
    def build_menu_widgets(self):
        """Constrói os widgets dentro do Frame do menu."""

        style = Style()
       
        style.configure("TButton", font=('Helvetica', 10, 'bold'))

        #Grid é um gerenciador de layout que organiza os widgets em uma grade de linhas e colunas.
        self.menu_frame.grid_columnconfigure(0, weight=1)
        self.menu_frame.grid_columnconfigure(1, weight=1)
        self.menu_frame.grid_columnconfigure(2, weight=1)

        self.menu_frame.grid_rowconfigure(0, weight=1) #Espaço vazio (margem)
        self.menu_frame.grid_rowconfigure(1, weight=1) #Titulo
        self.menu_frame.grid_rowconfigure(2, weight=4) #Espaço vazio (margem)
        self.menu_frame.grid_rowconfigure(3, weight=0) #Container de botões
        self.menu_frame.grid_rowconfigure(4, weight=1) #Espaço vazio (margem)

        self.button_container = ttk.Frame(self.menu_frame, bootstyle="primary") #Container botões

        self.button_container.grid(row=3, column=1, sticky="nsew", ipadx=30, pady=10)
        self.button_container.grid_rowconfigure(0, weight=1)
        self.button_container.grid_columnconfigure(0, weight=2)
        self.button_container.grid_columnconfigure(1, weight=1)
        self.button_container.grid_columnconfigure(2, weight=2)

        # Label de título
        title_label = ttk.Label(self.menu_frame, text="N-QUEENS", 
                                font=('Helvetica', 30, 'bold'), bootstyle="primary")
        title_label.grid(row=1, column=1, pady=10)

        # Botão para Iniciar o Jogo
        start_button = ttk.Button(self.button_container, text="INICIAR", 
                                  bootstyle="success", command=self.show_game)
        start_button.grid(row=0, column=0, ipadx=25, padx=10, pady=15, ipady=5, sticky="snew")

        # Botão para Configuração
        config_button = ttk.Button(self.button_container, text="CONFIGURAÇÃO", 
                                  bootstyle="warning", command=self.show_config)
        config_button.grid(row=0, column=1, ipadx=0, padx=0, pady=20, ipady=5, sticky="snew")
        
        # Botão de Sair
        exit_button = ttk.Button(self.button_container, text="SAIR", 
                                 bootstyle="danger", command=self.close_check_data)
        exit_button.grid(row=0, column=2, ipadx=35, padx=10, pady=15, ipady=5, sticky="snew")
        #Deixei ipadx maior, pois o texto é menor do que o INICIAR
        
    def show_menu(self):
        """Esconde o Canvas do jogo e mostra o Frame do menu."""
        # self.play_music("menu") 

        # Tenta remover o Canvas. O 'try-except' é útil caso ele ainda não tenha sido empacotado.
        try:
            self.canvas.pack_forget()
        except:
            pass # Ignora se o canvas ainda não estava visível
            
        # Empacota o Frame do menu para que ele preencha o espaço
        self.menu_frame.pack(fill="both", expand=True)

    def show_config(self):
        """Mostra o Frame de configuração (a ser implementado)."""
        messagebox.showinfo("Configuração", "Tela de configuração a ser implementada.")

    def show_game(self):
        """Esconde o Frame do menu e mostra o Canvas do jogo."""

        # self.play_music("game")
        self.define_rule_message()
        self.menu_frame.pack_forget()
        
        # Mostra o Canvas do jogo
        self.canvas.pack(fill="both", expand=True)

        # Se for a primeira vez, inicializa o tabuleiro, senão continua o jogo
        if not self.queens: # Se não houver rainhas, é um novo jogo
            self.init_board()
    
    def init_board(self):
        """Prepara e desenha um novo tabuleiro para o desafio."""
        self.queens.clear()
        
        all_solutions = self.solve_n_queens()
        if not all_solutions:
            messagebox.showerror("Erro", f"Não há solução para N={self.size}.")
            self.root.destroy()
            return
            
        self.solution = choice(all_solutions)
        
        self.board, self.colors = self.generate_color_regions()
        
        self.canvas.config(width=50 * self.size, height=50 * self.size)
        self.canvas.delete("all")
        self.display_board()
        
        self.start_time = time.time()

    def update_timer(self):
        """Atualiza o título da janela com o tempo decorrido."""
        if self.start_time:
            elapsed_time = time.time() - self.start_time
            minutes = int(elapsed_time // 60)
            seconds = int(elapsed_time % 60)
            title = ChessChallenge.title(minutes, seconds)
            self.root.title(title)
        
        self.root.after(1000, self.update_timer)

    def solve_n_queens(self):
        """Encontra todas as soluções para o problema clássico das N-rainhas usando backtracking."""

        def is_safe(board, row, col):
            """Verifica se a posição é segura para colocar uma rainha (sem considerar cores ou regras customizadas)."""
            for i in range(row):
                # Verifica coluna (board[i] == col) e diagonal (abs(board[i] - col) == abs(i - row))
                if board[i] == col or abs(board[i] - col) == abs(i - row):
                    return False
            return True

        def backtrack(row, board):
            """Função recursiva para encontrar soluções."""
            if row == self.size:
                solutions.append(board[:]) # Solução encontrada
                return
                
            for col in range(self.size):
                if is_safe(board, row, col):
                    board[row] = col
                    backtrack(row + 1, board)
                    board[row] = -1 # Backtrack

        solutions = []
        backtrack(0, [-1] * self.size)
        return solutions

    def generate_distinct_medium_pastel_colors(self):
        """Gera N cores distintas em tons pastéis médios para as regiões."""
        colors = []
        for _ in range(self.size):
            r = randint(150, 210)
            g = randint(150, 210)
            b = randint(150, 210)

            while any(
                    abs(r - int(c[1:3], 16)) < 20 and abs(g - int(c[3:5], 16)) < 20 and abs(b - int(c[5:], 16)) < 20 for
                    c in colors):
                r = randint(150, 210)
                g = randint(150, 210)
                b = randint(150, 210)

            colors.append(f"#{r:02x}{g:02x}{b:02x}")
        return colors

    def generate_color_regions(self):
        """
        Gera as regiões de cores adjacentes no tabuleiro baseadas em uma solução N-Rainhas.
        Cada rainha da solução define o índice de cor de sua região.
        """
        board = [[-1 for _ in range(self.size)] for _ in range(self.size)]
        colors = self.generate_distinct_medium_pastel_colors()
        
        # 1. Marca as casas das rainhas da SOLUÇÃO com seus índices de cor (0 a N-1)
        for i, col in enumerate(self.solution):
            board[i][col] = i 

        # 2. Preenche as casas restantes por proximidade (crescimento de região)
        adjacents_to_fill = [(row, col) for row in range(self.size) 
                             for col in range(self.size) if board[row][col] == -1]

        shuffle(adjacents_to_fill) 
        
        while adjacents_to_fill:
            row, col = adjacents_to_fill.pop()
            neighbors_colors = []
            
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                r, c = row + dr, col + dc
                
                if 0 <= r < self.size and 0 <= c < self.size and board[r][c] != -1:
                    neighbors_colors.append(board[r][c])
                    
            if neighbors_colors:
                board[row][col] = choice(neighbors_colors)
            else:
                adjacents_to_fill = [(row, col)] + adjacents_to_fill
                
        return board, colors

    def display_board(self):
        """Desenha o tabuleiro no canvas com as cores das regiões."""
        tile_size = 50
        for row in range(self.size):
            for col in range(self.size):
                color = self.colors[self.board[row][col]] 
                x1, y1 = col * tile_size, row * tile_size
                x2, y2 = x1 + tile_size, y1 + tile_size
                
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="black")
                
        self.canvas.bind("<Button-1>", self.place_queen)

    def place_queen(self, event):
        """Manipula o evento de clique para colocar, remover ou bloquear a colocação de uma rainha."""
        tile_size = 50
        col, row = event.x // tile_size, event.y // tile_size
        color_index = self.board[row][col]
        
        queen_data = (row, col, color_index)
        
        if queen_data in self.queens:
            self.remove_queen(row, col, color_index)
        elif self.is_safe(row, col, color_index):
            self.add_queen(row, col, color_index)
            self.win_message()
            if len(self.queens) == self.size:
                self.win_message()

    def add_queen(self, row, col, color_index):
        """Adiciona visualmente uma rainha ao tabuleiro e atualiza a lista de estado."""
        tile_size = 50
        x1, y1 = col * tile_size, row * tile_size
        self.queens.append((row, col, color_index))
        
        self.canvas.create_text(x1 + 25, y1 + 25, text="♛", fill="black", font=("Arial", 24), 
                                tags=f"queen-{row}-{col}")

    def remove_queen(self, row, col, color_index):
        """Remove visualmente uma rainha do tabuleiro e atualiza a lista de estado."""
        self.queens.remove((row, col, color_index))
        self.canvas.delete(f"queen-{row}-{col}")

    def is_safe(self, row, col, color_index):
        """Verifica se a nova rainha (row, col) é segura em relação a todas as rainhas existentes."""
        
        for q_row, q_col, q_color_index in self.queens:
            if (q_row == row or 
                q_col == col or 
                self.diagonal_rule(q_row, q_col, row, col) or 
                color_index == q_color_index):
                return False
        return True

    def win_message(self):
        """Exibe a mensagem de vitória e pergunta sobre o próximo desafio."""
        self.canvas.unbind("<Button-1>")

        answer = Messagebox.yesno(
            title="Parabéns!",
            message="Você venceu! Deseja jogar novamente com um tabuleiro maior?"
        )
        
        if answer == "Yes":
            self.next_challenge()
        else:
            self.root.destroy()
    
    def define_rule_message(self):
        """Exibe o diálogo para definir a regra diagonal."""
        answer = Messagebox.yesno(
            title="Regras!",
            message="Usar a regra de diagonal adjacente?"
        )
        if answer == "Yes":
            self.diagonal_rule = self.RULES.get("ADJACENT_DIAGONAL")
        else:
            self.diagonal_rule = self.RULES.get("FULL_DIAGONAL")

    def next_challenge(self):
        """Avança para o próximo nível (aumenta N) e reinicia o jogo."""
        self.size += 1
        self.queens.clear()
        self.init_board()

    @staticmethod
    def title(minutes=0, seconds=0):
        """Formata o título da janela com o cronômetro."""
        return f"N-Queens Challenge - {minutes:02}:{seconds:02}"
    
def main():
    """Função principal para iniciar a aplicação."""
    # N inicial do tabuleiro (por exemplo, 6x6)
    n = 6 

    # Cria a janela principal com o tema 'vapor' do ttkbootstrap
    root = ttk.Window(themename='vapor') 
    _ = ChessChallenge(root, n)
    root.mainloop()

if __name__ == "__main__":
    main()