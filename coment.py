# Importações Necessárias
import sys
import time
import tkinter as tk
from random import choice, randint, shuffle
import ttkbootstrap as ttk
from ttkbootstrap.dialogs import Messagebox

# --- 1. GAME MODEL/LOGIC (A lógica complexa do N-Queens) ---

class GameLogic:
    """Contém a lógica pura do N-Queens e a geração de cores/regiões."""
    
    RULES = {
        "FULL_DIAGONAL" : lambda qr, qc, r, c: abs(qr - r) == abs(qc - c),
        "ADJACENT_DIAGONAL" : lambda qr, qc, r, c: qr - 1 <= r <= qr + 1 and qc - 1 <= c <= qc + 1
    }

    def __init__(self, size, diagonal_rule_name):
        self.size = size
        self.diagonal_rule = self.RULES.get(diagonal_rule_name)
        self.queens = [] # Rainhas colocadas pelo jogador (r, c, color_index)
        self.solution = [] # Solução válida escolhida para basear as cores
        self.board = [] # Tabuleiro lógico com os índices das cores
        self.colors = [] # Lista de códigos hexadecimais das cores
        self.start_time = time.time()
        self.init_game_state()

    def init_game_state(self):
        """Inicializa o estado do tabuleiro e encontra a solução base."""
        self.queens.clear()
        # Encontra a solução base
        all_solutions = self.solve_n_queens()
        if not all_solutions:
            # Garante que N-Queens tenha solução para o N atual (N < 4 não tem solução)
            # Para N=1, 2, 3 não há solução, mas N=6 é o padrão inicial.
            if self.size < 4 and self.size > 1:
                 raise ValueError(f"N-Queens não tem solução para N={self.size}")
            
        self.solution = choice(all_solutions)
        # Gera o tabuleiro de cores
        self.board, self.colors = self.generate_color_regions()
        self.start_time = time.time()

    def solve_n_queens(self):
        """Encontra todas as soluções para o problema das N-rainhas usando Backtracking."""
        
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
                    board[row] = -1
                    
        solutions = []
        backtrack(0, [-1] * self.size)
        return solutions

    def generate_distinct_medium_pastel_colors(self):
        """Gera N cores em formato hexadecimal ('#rrggbb') que são visualmente distintas."""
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
        """Gera as regiões de cores por adjacência."""
        board = [[-1 for _ in range(self.size)] for _ in range(self.size)]
        colors = self.generate_distinct_medium_pastel_colors()
        
        for i, col in enumerate(self.solution):
            board[i][col] = i
            
        adjacents_to_fill = [(row, col) for row in range(self.size) for col in range(self.size) if
                             board[row][col] == -1]

        shuffle(adjacents_to_fill)
        
        while adjacents_to_fill:
            row, col = adjacents_to_fill.pop()
            neighbors = []
            
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                r, c = row + dr, col + dc
                if 0 <= r < self.size and 0 <= c < self.size and board[r][c] != -1:
                    neighbors.append(board[r][c])
            
            if neighbors:
                board[row][col] = choice(neighbors)
            else:
                adjacents_to_fill = [(row, col)] + adjacents_to_fill
        
        return board, colors

    def try_place_queen(self, row, col, color_index):
        """Tenta adicionar uma rainha e retorna o status da ação."""
        queen_id = (row, col, color_index)

        if queen_id in self.queens:
            # Rainha já está aqui, remove
            self.queens.remove(queen_id)
            return "REMOVED"
        
        if self._is_safe(row, col, color_index):
            # Posicionamento seguro, adiciona
            self.queens.append(queen_id)
            if len(self.queens) == self.size:
                return "WIN"
            return "ADDED"
        
        return "BLOCKED" # Movimento inválido

    def _is_safe(self, row, col, color_index):
        """Verifica as 4 regras de ataque/restrição."""
        for q_row, q_col, q_color_index in self.queens:
            # 1. Mesma Linha | 2. Mesma Coluna
            if q_row == row or q_col == col: 
                return False
            # 3. Diagonal (regra escolhida)
            if self.diagonal_rule(q_row, q_col, row, col):
                return False
            # 4. Mesma Cor/Região
            if color_index == q_color_index:
                return False
        return True
    
    @staticmethod
    def format_time(elapsed_time):
        """Formata o tempo (em segundos) para M:SS."""
        minutes = int(elapsed_time // 60)
        seconds = int(elapsed_time % 60)
        return f"Queens - {minutes:02}:{seconds:02}"


# --- 2. VIEW CLASSES (As "Telas" da Aplicação) ---

class StartView(ttk.Frame):
    """A tela inicial (Start Screen) da aplicação."""

    def __init__(self, parent, controller):
        # StartView HERDA de ttk.Frame, tornando-a uma tela
        super().__init__(parent)
        self.controller = controller
        
        # Centraliza o conteúdo dentro deste Frame
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        # Frame interno para conter o título e botão
        main_frame = ttk.Frame(self, padding=40)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=50, pady=50)
        main_frame.columnconfigure(0, weight=1)
        
        # Título
        ttk.Label(
            main_frame,
            text="Bem-vindo ao N-Queens Challenge",
            font=("Helvetica", 24, "bold"),
            anchor="center"
        ).pack(pady=(20, 10))
        
        # Descrição
        ttk.Label(
            main_frame,
            text="Seu objetivo é colocar N rainhas no tabuleiro sem que elas se ataquem e sem ocupar células da mesma cor/região.",
            font=("Helvetica", 12),
            wraplength=400,
            anchor="center"
        ).pack(pady=(0, 30))

        # Botão para Iniciar o Jogo
        ttk.Button(
            main_frame,
            text="Iniciar Jogo (N=6)",
            command=self.show_game_settings,
            style="success.TButton" # Estilo verde moderno do ttkbootstrap
        ).pack(pady=20, ipadx=10, ipady=5)

    def show_game_settings(self):
        """Chama o controlador para configurar e mostrar a tela do jogo."""
        # Configurações iniciais: N=6 e regra diagonal padrão
        self.controller.start_game(size=6, rule="FULL_DIAGONAL")


class GameView(ttk.Frame):
    """A tela principal do jogo (Antiga ChessChallenge)."""

    # CORREÇÃO AQUI: Removemos 'size' do __init__
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        # Define um valor inicial. O valor real será definido em start_new_game()
        self.size = 6 
        self.game_model = None
        self.queen_cell_size = 50

        # Frame de controle para o Canvas e Botões (usa pack)
        self.main_frame = ttk.Frame(self)
        self.main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # 0. Placeholder para o Canvas (tabuleiro)
        self.canvas = None
        
        # 1. Configurações de UI: Labels e Botões
        self.time_var = tk.StringVar(value="Queens - 00:00")
        ttk.Label(self.main_frame, textvariable=self.time_var, font=("Arial", 14, "bold")).pack(pady=(0, 10))

        control_frame = ttk.Frame(self.main_frame)
        control_frame.pack(pady=10)
        
        ttk.Button(control_frame, text="Novo Desafio (+1 N)", command=self.next_challenge, style="info.TButton").pack(side='left', padx=10)
        ttk.Button(control_frame, text="Voltar ao Início", command=lambda: self.controller.show_frame(StartView), style="warning.TButton").pack(side='left', padx=10)


    def start_new_game(self, size, rule):
        """Inicializa um novo jogo com as configurações dadas."""
        self.size = size # Atualiza o tamanho da view
        
        # 1. Cria a Lógica do Jogo (Model)
        try:
            self.game_model = GameLogic(size, rule)
        except ValueError as e:
            Messagebox.showerror("Erro de Setup", str(e))
            self.controller.show_frame(StartView)
            return

        # 2. Configura o Canvas (View)
        if self.canvas:
            self.canvas.destroy()

        canvas_size = self.queen_cell_size * self.size
        self.canvas = tk.Canvas(self.main_frame, width=canvas_size, height=canvas_size)
        
        # Centraliza o canvas no frame usando .pack()
        self.canvas.pack(pady=10)
        
        self.display_board() # Desenha o tabuleiro
        self.update_timer() # Inicia/Reinicia o timer

        # Atualiza a geometria da janela para se ajustar ao novo tamanho (N+1)
        self.controller.adjust_window_size(canvas_size, canvas_size)


    def update_timer(self):
        """Atualiza o cronômetro no Label da tela."""
        if not self.game_model: return
        
        elapsed_time = time.time() - self.game_model.start_time
        self.time_var.set(GameLogic.format_time(elapsed_time))
        
        # Agenda a próxima chamada (1 segundo)
        self.controller.root.after(1000, self.update_timer)


    def display_board(self):
        """Desenha o tabuleiro no Canvas usando os índices de cor gerados."""
        self.canvas.delete("all")
        
        for row in range(self.size):
            for col in range(self.size):
                # Obtém o código hexadecimal da cor usando o índice
                color = self.game_model.colors[self.game_model.board[row][col]]
                x1, y1 = col * self.queen_cell_size, row * self.queen_cell_size
                x2, y2 = x1 + self.queen_cell_size, y1 + self.queen_cell_size
                
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="black")
        
        # Associa o clique do botão esquerdo do mouse à função place_queen
        self.canvas.bind("<Button-1>", self.place_queen)


    def place_queen(self, event):
        """Manipula o evento de clique e atualiza o estado do jogo."""
        col, row = event.x // self.queen_cell_size, event.y // self.queen_cell_size
        color_index = self.game_model.board[row][col]

        result = self.game_model.try_place_queen(row, col, color_index)

        if result == "REMOVED":
            self._update_queen_view(row, col, remove=True)
        elif result == "ADDED":
            self._update_queen_view(row, col, remove=False)
        elif result == "WIN":
            self._update_queen_view(row, col, remove=False) # Adiciona a última rainha
            self.win_message()
            
    def _update_queen_view(self, row, col, remove):
        """Desenha ou remove a rainha do Canvas."""
        tag = f"queen-{row}-{col}"
        if remove:
            self.canvas.delete(tag)
        else:
            x1, y1 = col * self.queen_cell_size, row * self.queen_cell_size
            # Desenha o ícone '♛' no centro da célula
            self.canvas.create_text(
                x1 + 25, y1 + 25, 
                text="♛", 
                fill="black", 
                font=("Arial", 24), 
                tags=tag
            )

    def win_message(self):
        """Exibe a mensagem de vitória e pergunta sobre o próximo desafio."""
        self.canvas.unbind("<Button-1>") # Desativa os cliques
        
        awnser = Messagebox.yesno(
            title="Parabéns!", 
            message="Você venceu! Deseja jogar novamente com um tabuleiro maior?"
        )
        
        if awnser == "Yes":
            self.next_challenge() # Aumenta o N e reinicia o jogo
        else:
            self.controller.show_frame(StartView) # Volta para a tela inicial

    def next_challenge(self):
        """Configura o jogo para o próximo nível (N+1)."""
        new_size = self.size + 1
        # Assumindo a regra FULL_DIAGONAL para o próximo nível
        self.start_new_game(new_size, "FULL_DIAGONAL")


# --- 3. APPLICATION CONTROLLER (Gerencia a Janela e a Troca de Telas) ---

class App(ttk.Window):
    """Classe principal (Controller) para gerenciar a aplicação e as views."""

    def __init__(self, *args, **kwargs):
        # Chama o construtor do ttk.Window (janela principal)
        super().__init__(themename='solar', *args, **kwargs)
        self.title("N-Queens Challenge")
        self.protocol("WM_DELETE_WINDOW", self.close_check_data)
        
        # 1. Cria o contêiner principal para empilhar os Frames
        container = ttk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        
        # 2. Instancia as Views (Telas) e as empilha
        for F in (StartView, GameView):
            page_name = F.__name__
            # Cria a instância da tela, passando o 'container' como parent e 'self' (App) como controller
            # Agora funciona, pois GameView não exige 'size' no __init__
            frame = F(parent=container, controller=self) 
            self.frames[page_name] = frame

            # Posiciona o frame na grade (grid) na posição (0, 0), fazendo com que todos se sobreponham
            frame.grid(row=0, column=0, sticky="nsew")

        # 3. Exibe a tela inicial
        self.show_frame(StartView)
        # Define um tamanho inicial para a tela de boas-vindas
        self.adjust_window_size(500, 300) 

    def adjust_window_size(self, width, height):
        """Ajusta e centraliza a janela com base no tamanho do Canvas do jogo."""
        # Se for a tela inicial, o preenchimento (padding) é menor
        is_game_view = self.frames["GameView"].winfo_ismapped() 
        padding = 100 if is_game_view else 50
        
        window_width = width + padding
        window_height = height + padding
        
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        pos_x = (screen_width - window_width) // 2
        pos_y = (screen_height - window_height) // 2
        
        self.geometry(f"{window_width}x{window_height}+{pos_x}+{pos_y}")

    def show_frame(self, cont):
        """Traz o Frame especificado (cont) para a frente (topo da pilha)."""
        frame = self.frames[cont.__name__]
        frame.tkraise() # Coloca este Frame no topo, escondendo os outros.

    def start_game(self, size, rule):
        """Configura e inicia o jogo, depois exibe a tela GameView."""
        game_view = self.frames["GameView"]
        
        # Diálogo para Escolha da Regra (simulando a pergunta original)
        answer = Messagebox.yesno(
            title = "Regras!", 
            message = "Usar a regra de diagonal adjacente?"
            )
        
        rule_name = "ADJACENT_DIAGONAL" if answer == "Yes" else "FULL_DIAGONAL"

        # Inicializa o estado do jogo na GameView
        game_view.start_new_game(size, rule_name)
        
        # Exibe a GameView
        self.show_frame(GameView)

    def close_check_data(self):
        """Exibe um diálogo de confirmação antes de fechar a aplicação."""
        answer = Messagebox.yesno(
            "Você realmente deseja sair do N-Queens?", 
            title='Confirmação',
            )
        if (answer == "Yes"):
            self.destroy()
            sys.exit()

# --- PONTO DE ENTRADA ---

if __name__ == "__main__":
    app = App()
    app.mainloop()
