import sys
import time
import tkinter as tk
from random import choice, randint, shuffle
# Não é mais necessário importar messagebox do tkinter, usamos a do ttkbootstrap
import ttkbootstrap as ttk
from ttkbootstrap.dialogs import Messagebox
from ttkbootstrap.constants import * # Importa todas as constantes do ttkbootstrap

class ChessChallenge:
    RULES = {
        # Regra de diagonal completa
        "FULL_DIAGONAL" : lambda qr, qc, r, c: abs(qr - r) == abs(qc - c),
        # Regra de diagonal adjacente (apenas casas vizinhas na diagonal)
        "ADJACENT_DIAGONAL" : lambda qr, qc, r, c: qr - 1 <= r <= qr + 1 and qc - 1 <= c <= qc + 1
    }

    def __init__(self, root, initial_size):
        self.root = root
        self.root.title(ChessChallenge.title())
        self.size = initial_size  # Tamanho inicial do tabuleiro
        
        self.diagonal_rule = None
        self.solution = self.colors = self.queens = []
        self.board = []
        self.start_time = None
        
        # Variáveis para armazenar os frames/widgets principais
        self.canvas = None
        self.menu_frame = None

        # Exibe o menu primeiro
        self.menuScreen()
        
    def _center_window(self, width, height):
        """Centraliza a janela na tela e aplica as dimensões."""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        pos_x = (screen_width - width) // 2
        pos_y = (screen_height - height) // 2
        self.root.geometry(f"{width}x{height}+{pos_x}+{pos_y}")
        self.root.update_idletasks() # Garante o dimensionamento correto

    def menuScreen(self):
        """Cria e exibe o menu principal na janela root."""
        
        # Limpa qualquer conteúdo anterior na janela root
        for widget in self.root.winfo_children():
            widget.destroy()

        # Cria e configura o Frame do Menu
        self.menu_frame = ttk.Frame(self.root, padding="20")
        self.menu_frame.pack(fill=BOTH, expand=YES)
        
        # Centraliza a janela para o tamanho do menu
        self._center_window(400, 300)

        # Título
        ttk.Label(self.menu_frame, text="N-Queens Challenge", 
                  font=("Helvetica", 24, "bold"), 
                  bootstyle="primary").pack(pady=20)
        
        # Botão Iniciar Jogo
        ttk.Button(
            self.menu_frame, 
            text="Iniciar Jogo", 
            command=self.start_game, 
            bootstyle="success-outline",
            width=20
        ).pack(pady=10)
        
        # Botão Sair
        ttk.Button(
            self.menu_frame, 
            text="Sair", 
            command=self.close_check_data, 
            bootstyle="danger",
            width=20
        ).pack(pady=10)

    def start_game(self):
        """Prepara e inicia o jogo do tabuleiro N-Queens."""
        
        # 1. Limpa o frame do menu da janela root
        self.menu_frame.destroy()
        
        # 2. Pergunta sobre a regra
        answer = Messagebox.yesno(
            title = "Regras!", 
            message = "Usar a regra de diagonal adjacente?"
            )
        if (answer == "Yes"):
            self.diagonal_rule = self.RULES.get("ADJACENT_DIAGONAL")
        else:
            self.diagonal_rule = self.RULES.get("FULL_DIAGONAL")
            
        # 3. Configura a janela para o tamanho do jogo
        window_width = 50 * self.size
        window_height = 50 * self.size
        self._center_window(window_width, window_height)
        self.root.protocol("WM_DELETE_WINDOW", self.close_check_data)

        # 4. Cria o Canvas do jogo
        self.canvas = tk.Canvas(self.root, width=window_width, height=window_height)
        self.canvas.pack(fill=BOTH, expand=YES)

        # 5. Inicia o jogo
        self.init_board()
        self.update_timer()

    def close_check_data(self):
        """Confirmação ao tentar fechar a janela."""
        answer = Messagebox.yesno(
            "Você realmente deseja sair do N-Queens?", 
            title='Confirmação',
            )
        if (answer == "Yes"):
            self.root.destroy()
            sys.exit()
            
    def init_board(self):
        """Inicializa ou reinicia o tabuleiro do jogo."""
        self.queens.clear()
        
        # Gera uma nova solução, tabuleiro e cores
        solutions = self.solve_n_queens()
        if not solutions:
             # Caso não haja solução para N (ex: N=2 ou N=3), trata-se
             Messagebox.show_error(f"Não há solução para o tabuleiro {self.size}x{self.size}.", title="Erro")
             self.root.destroy()
             sys.exit()
             
        self.solution = choice(solutions)
        self.board, self.colors = self.generate_color_regions()
        
        # Redimensiona o canvas e limpa o conteúdo (necessário para next_challenge)
        if self.canvas:
            self.canvas.config(width=50 * self.size, height=50 * self.size)
            self.canvas.delete("all")
            
        self.display_board()
        self.start_time = time.time()

    def update_timer(self):
        """Atualiza o título da janela com o tempo decorrido."""
        # Se o canvas não existe mais (tela de menu), apenas retorna
        if not self.canvas or not self.start_time:
            return 
            
        elapsed_time = time.time() - self.start_time
        minutes = int(elapsed_time // 60)
        seconds = int(elapsed_time % 60)
        title = ChessChallenge.title(minutes, seconds)
        self.root.title(title)
        self.root.after(1000, self.update_timer)  # Atualiza a cada 1 segundo

    def solve_n_queens(self):
        """Encontra todas as soluções para o problema das N-rainhas."""
        def is_safe(board, row, col):
            for i in range(row):
                if board[i] == col or abs(board[i] - col) == abs(i - row):
                    return False
            return True

        def backtrack(row, board):
            if row == self.size:
                solutions.append(board[:])
                return
            for col in range(self.size):
                if is_safe(board, row, col):
                    board[row] = col
                    backtrack(row + 1, board)
        
        solutions = []
        backtrack(0, [-1] * self.size)
        return solutions

    def generate_distinct_medium_pastel_colors(self):
        """Gera n cores distintas em tons pastéis médios."""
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
        """Gera as regiões adjacentes de cores no tabuleiro (Map Coloring)."""
        board = [[-1 for _ in range(self.size)] for _ in range(self.size)]
        colors = self.generate_distinct_medium_pastel_colors()
        
        # Marca as casas das rainhas na solução com seus índices
        for i, col in enumerate(self.solution):
            board[i][col] = i 
            
        adjacents_to_fill = [(row, col) for row in range(self.size) for col in range(self.size) if
                                 board[row][col] == -1]

        shuffle(adjacents_to_fill)
        while adjacents_to_fill:
            row, col = adjacents_to_fill.pop()
            neighbors = []
            # Verifica vizinhos (cima, baixo, esquerda, direita)
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                r, c = row + dr, col + dc
                if 0 <= r < self.size and 0 <= c < self.size and board[r][c] != -1:
                    neighbors.append(board[r][c])
            
            if neighbors:
                # Se tem vizinho colorido, atribui uma cor de um vizinho
                board[row][col] = choice(neighbors)
            else:
                # Se não tem vizinho colorido, coloca de volta para tentar depois
                adjacents_to_fill.insert(0, (row, col))
                
        return board, colors

    def display_board(self):
        """Exibe o tabuleiro com cores na interface gráfica."""
        for row in range(self.size):
            for col in range(self.size):
                color = self.colors[self.board[row][col]]
                x1, y1 = col * 50, row * 50
                x2, y2 = x1 + 50, y1 + 50
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="black")
        self.canvas.bind("<Button-1>", self.place_queen)

    def place_queen(self, event):
        """Manipulador de clique para colocar/remover rainhas."""
        col, row = event.x // 50, event.y // 50
        color_index = self.board[row][col]
        
        if (row, col, color_index) in self.queens:
            self.remove_queen(row, col, color_index)
        elif self.is_safe(row, col, color_index):
            self.add_queen(row, col, color_index)
            # Verifica se o jogo foi vencido
            if len(self.queens) == self.size:
                self.win_message()
        


    def add_queen(self, row, col, color_index):
        """Adiciona uma rainha visualmente e à lista."""
        x1, y1 = col * 50, row * 50
        self.queens.append((row, col, color_index))
        self.canvas.create_text(x1 + 25, y1 + 25, text="♛", fill="black", font=("Arial", 24), tags=f"queen-{row}-{col}")

    def remove_queen(self, row, col, color_index):
        """Remove uma rainha visualmente e da lista."""
        self.queens.remove((row, col, color_index))
        self.canvas.delete(f"queen-{row}-{col}")

    def is_safe(self, row, col, color_index):
        """Verifica se a posição é segura para uma rainha (linha, coluna, diagonal, cor)."""
        for q_row, q_col, q_color in self.queens:
            # 1. Mesma linha ou mesma coluna
            if q_row == row or q_col == col:
                return False
            # 2. Mesma diagonal (usando a regra escolhida)
            if self.diagonal_rule(q_row, q_col, row, col):
                return False
            # 3. Mesma região de cor
            if color_index == q_color:
                return False
        return True

    def win_message(self):
        """Exibe mensagem de vitória e pergunta sobre o próximo desafio."""
        # Impede cliques adicionais no tabuleiro
        self.canvas.unbind("<Button-1>")

        awnser = Messagebox.yesno(
            title="Parabéns!", 
            message="Você venceu! Deseja jogar novamente com um tabuleiro maior?"
        )
        if awnser == "Yes":
            self.next_challenge()
        else:
            self.root.destroy()

    def next_challenge(self):
        """Avança para o próximo nível (aumenta N)."""
        self.size += 1
        self.queens.clear()
        
        # Redimensiona a janela para o novo tamanho do tabuleiro
        window_width = 50 * self.size
        window_height = 50 * self.size
        self._center_window(window_width, window_height)

        self.init_board()
        self.update_timer()
        
    @staticmethod
    def title(minutes=0, seconds=0):
        """Retorna a string de título formatada com o tempo."""
        return f"N-Queens - {minutes:02}:{seconds:02}"
    
def main():
    n = 6  # Tamanho inicial do tabuleiro (N-Queens)
    # Cria a janela raiz usando ttkbootstrap.Window e o tema 'solar'
    root = ttk.Window(themename='solar') 
    
    app = ChessChallenge(root, n)
    root.mainloop()

if __name__ == "__main__":
    main()