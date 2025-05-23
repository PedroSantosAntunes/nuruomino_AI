# nuruomino.py: Template para implementação do projeto de Inteligência Artificial 2024/2025.
# Devem alterar as classes e funções neste ficheiro de acordo com as instruções do enunciado.
# Além das funções e classes sugeridas, podem acrescentar outras que considerem pertinentes.

# Grupo 00:
# 00000 Nome1
# 00000 Nome2


from search import Problem, Node, depth_first_tree_search, breadth_first_tree_search, depth_first_graph_search, astar_search, greedy_search
from sys import stdin

all_pieces = {
    "L":[ #[ coordinates to fill with letter,   to fill with X]
        [[(0,0), (1,0), (2,0), (2,1)],       [(1,1)]],      # L1
        [[(0,0), (0, -1), (0,-2), (1, -2)],  [(1,-1)]],     # L2
        [[(0,0), (0,1), (0,2), (-1,2)],      [(-1,1)]],     # L3
        [[(0,0), (-1,0), (-2,0), (-2,-1)],   [(-1,-1)]],    # L4

        [[(0,0), (1,0), (2,0), (2,-1)],      [(1,-1)]],     # Li1
        [[(0,0), (0,1), (0,2), (1,2)],       [(1,1)]],      # Li2
        [[(0,0), (0,-1), (0,-2), (-1,-2)],   [(-1,-1)]],    # Li3
        [[(0,0), (-1,0), (-2,0), (-2,1)],    [(-1,1)]],     # Li4

    ],
    "I":[
        [[(0,0), (0,1), (0,2), (0,3)], []],       # I1
        [[(0,0), (1,0), (2,0), (3,0)], []],       # I2
    ],
    "S":[
        [[(0,0), (1,0),(1,1),(2,1)], [(0,1), (2,0)] ],         # S1
        [[(0,0), (0,-1),(1,-1),(1,-2)], [(0,-2), (1,0)] ],      # S2
        [[(0,0), (-1,0),(-1,1),(-2,1)], [(0,1), (-2,0)] ],      # S3
        [[(0,0), (0,1),(1,1),(1,2)], [(1,0), (0,2)] ],         # S4
    ],
    "T":[
        [[(0,0), (0,1),(0,2),(-1,1)], [(-1,0), (-1,2)] ],        # T1
        [[(0,0), (1,0),(2,0),(1,1)], [(0,1), (2,1)] ],         # T2
        [[(0,0), (0,-1),(0,-2),(1,-1)], [(1,-2), (1,0)] ],      # T3
        [[(0,0), (-1,0),(-2,0),(-1,-1)], [(0,-1), (-2,-1)] ],     # T4
    ],
}


def print_merged_grid(grid1, grid2):
    rows = len(grid1)
    cols = len(grid1[0])
    for r in range(rows):
        row_out = []
        for c in range(cols):
            if grid1[r][c] == 'X':
                row_out.append(str(grid2[r][c]))
            else:
                row_out.append(str(grid1[r][c]))
        if r == rows - 1:
            # last line, no newline
            print('\t'.join(row_out), end='')
        else:
            print('\t'.join(row_out))



board_rows = 0
board_cols = 0
regions = []     # each index holds a list of coordinates of the all the region with the index number
borders = []     # each index holds a list of coordinates of the region border with the index number
num_regions = 0

neighbors = []
original = []

is_backtracking=False
target_action=[]




# helpers
def is_inside_board(r, c):
    return 0 <= r < board_rows and 0 <= c < board_cols

def translate_piece(default_piece_coors, row, col):
    translated = set()
    for piece_r, piece_c in default_piece_coors:
        r, c = row + piece_r, col + piece_c
        if not is_inside_board(r, c):
            return (None, False)
        translated.add((r, c))
    return (translated, True)

def is_piece(value):
    return isinstance(value, str) and value != 'X'

def on_border(row, col, region):
    return (row, col) in borders[region]

def get_diagonals(directions):
    sums = []
    for i in range(len(directions)):
        for j in range(i + 1, len(directions)):  # ensures j > i to avoid repeats
            a = directions[i]
            b = directions[j]

            res_1 =a[0] + b[0]
            res_2 =  a[1] + b[1]
            if(res_1==0 and res_2 == 0):
                continue

            sums.append((res_1, res_2))

    return sums





def pieces_touch(piece1_coors, piece2_coors):
    for r1, c1 in piece1_coors:
        for r2, c2 in piece2_coors:
            if abs(r1 - r2) + abs(c1 - c2) == 1:  # Manhattan distance = 1 → touching
                return True
    return False


def add_to_islands(islands, new_region, piece_coordinates):
    new_entry = (new_region, piece_coordinates)
    touching_islands = []
    untouched_islands = []

    # Separate touching and non-touching islands
    for island in islands:
        found_touch = False
        for _, coords in island:
            if pieces_touch(piece_coordinates, coords):
                found_touch = True
                break
        if found_touch:
            touching_islands.append(island)
        else:
            untouched_islands.append(island)

    # Merge logic
    if not touching_islands:
        new_islands = untouched_islands + [[new_entry]]
    else:
        merged = [new_entry]
        for isl in touching_islands:
            merged.extend(isl)
        new_islands = untouched_islands + [merged]

    return new_islands


def exists_isolated_island(islands, filled, board):
    for island in islands:
        island_regions = set(reg for reg, _ in island)
        island_neighbors = set()

        for reg in island_regions:
            for nei in neighbors[reg]:
                if nei not in island_regions:
                    island_neighbors.add(nei)

        # An island is only isolated if all external neighbors are filled
        if island_neighbors and all(n in filled for n in island_neighbors):
            # # Build grid to highlight isolated island and other pieces differently
            # display_grid = [['.' for _ in row] for row in board]

            # isolated_coords = set()
            # for _, coords in island:
            #     isolated_coords.update(coords)

            # for r in range(len(board)):
            #     for c in range(len(board[0])):
            #         val = board[r][c]
            #         if (r, c) in isolated_coords:
            #             display_grid[r][c] = val  # normal
            #         elif val not in ('.', ' '):
            #             display_grid[r][c] = (str(val)).lower()  # dim

            # print("Isolated island on the board:")
            # print_colored_matrix_with_dim(display_grid)
            return True

    return False




class Board:
    """Representação interna de um tabuleiro do Puzzle Nuruomino."""

    def __init__(self, grid, filled, placed, actions, conflicts):
        self.grid = grid
        self.filled = filled
        self.placed = placed
        self.actions = actions
        self.islands=[]
        self.conflicts=conflicts
        self.last_placed=[]


    def adjacent_regions(self, region:int) -> list:
        """Devolve uma lista das regiões que fazem fronteira com a região enviada no argumento."""
        adjacent = set()
        for i, j in borders[region]:
            for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                ni, nj = i + di, j + dj
                if 0 <= ni < board_rows and 0 <= nj < board_cols:
                    neighbor_region = self.grid[ni][nj]
                    if isinstance(neighbor_region, int) and neighbor_region != region:
                        adjacent.add(neighbor_region)
        return adjacent


    def can_put_piece(self, region_number, piece_name, piece_coors, blocker_coors)->bool:

        # for the blocker_coors:
        #   all on top of region numbers
        for blocker_row, blocker_col in blocker_coors:
            val = self.get_value(blocker_row, blocker_col)
            isLetter = not isinstance(val, int)
            isBlocker = (val=='X')

            if( isLetter and not isBlocker):
                return False

        """for the piece_coors:
          all inside region with region_number
          doesnt touch piece with same piece_name

          doesnt create a 2x2 square
          at least one square of the piece is on the border
          """

        isOnBorder = False

        tempGrid = [row[:] for row in self.grid]

        # temporarly put piece
        for piece_row, piece_col in piece_coors:
            if(self.get_value(piece_row, piece_col) != region_number):
                return False
            tempGrid[piece_row][piece_col] = piece_name


        for piece_row, piece_col in piece_coors:
            # check if entire piece is inside same region

            touching_coors = []

            # check for touching other pieces
            for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                ni, nj = piece_row + di, piece_col + dj

                if(not is_inside_board(ni, nj)):
                    continue

                next_temp_value = self.get_value(ni, nj, tempGrid)
                next_value = self.get_value(ni, nj)

                # check if touches same type
                if(next_value == piece_name):
                    return False

                if(is_piece(next_temp_value)):
                    touching_coors.append((di,dj))      # keep direction where touch is

            # check for 2x2
            if(len(touching_coors) > 1):
                diagonals = get_diagonals(touching_coors)
                for diag_i, diag_j in diagonals:
                    diag_type = self.get_value(diag_i+piece_row, diag_j+piece_col, tempGrid)
                    if(is_piece(diag_type)):
                        return False

            # check if on border
            if( on_border(piece_row, piece_col, region_number) ):
                isOnBorder=True


        return isOnBorder


    # same as can put but checks if piece is toching other filled regions and not touching any
    def can_keep_piece(self, region_number, piece_name, piece_coors, blocker_coors):
        # for the blocker_coors:
        #   all on top of region numbers
        for blocker_row, blocker_col in blocker_coors:
            val = self.get_value(blocker_row, blocker_col)
            isLetter = not isinstance(val, int)
            isBlocker = (val=='X')

            if( isLetter and not isBlocker):
                return False

        tempGrid = [row[:] for row in self.grid]

        # temporarly put piece
        for piece_row, piece_col in piece_coors:
            if(self.get_value(piece_row, piece_col) != region_number):
                return False
            tempGrid[piece_row][piece_col] = piece_name

        for piece_row, piece_col in piece_coors:

            touching_coors = []

            # check for touching other pieces
            for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                ni, nj = piece_row + di, piece_col + dj

                if(not is_inside_board(ni, nj)):
                    continue

                next_temp_value = self.get_value(ni, nj, tempGrid)
                next_value = self.get_value(ni, nj)

                # check if touches same type
                if(next_value == piece_name):
                    return False

                if(is_piece(next_temp_value)):
                    touching_coors.append((di,dj))      # keep direction where touch is



            # check for 2x2
            if(len(touching_coors) > 1):
                diagonals = get_diagonals(touching_coors)
                for diag_i, diag_j in diagonals:
                    diag_type = self.get_value(diag_i+piece_row, diag_j+piece_col, tempGrid)
                    if(is_piece(diag_type)):
                        return False



        result_islands = add_to_islands(self.islands, region_number, piece_coors)

        result_filled = self.filled | {region_number}

        isolated = exists_isolated_island(result_islands, result_filled, tempGrid)
        

        # if all touching regions are filled and the piece isnt touching any other piece return false
        # so action only good if either touches another piece or all close regions arent filled






        return not isolated

    def get_touching_regions(self, coords, region_number):
        directions = [(-1, 0),( 0, -1),( 0, 1), ( 1, 0)]

        touching = set()


        for row, col in coords:
            for di, dj in directions:
                res_i = row+di
                res_j=col+dj
                if(not is_inside_board(res_i, res_j)):
                    continue

                val = self.get_value(res_i, res_j)
                if(not (res_i, res_j) in coords and val != region_number and not is_piece(val)):
                    touching.add((res_i, res_j))

        return touching

    def get_surround_coords(self, coords, region_number):
        # return coords that are around the given coords in all directions
        # except the coords themselfs
        # except coords that belong to the same region

        directions = [(-1, -1), (-1, 0), (-1, 1),
                        ( 0, -1),          ( 0, 1),
                        ( 1, -1), ( 1, 0), ( 1, 1)]

        surrounding = set()


        for row, col in coords:
            for di, dj in directions:
                res_i = row+di
                res_j=col+dj
                if(not is_inside_board(res_i, res_j)):
                    continue

                if(not (res_i, res_j) in coords and self.get_value(res_i, res_j) != region_number):
                    surrounding.add((res_i, res_j))

        return surrounding


    def get_surround_regions(self, coords, region_number):
        # return coords that are around the given coords in all directions
        # except the coords themselfs
        # except coords that belong to the same region

        directions = [(-1, -1), (-1, 0), (-1, 1),
                        ( 0, -1),          ( 0, 1),
                        ( 1, -1), ( 1, 0), ( 1, 1)]

        surrounding = set()


        for row, col in coords:
            for di, dj in directions:
                res_i = row+di
                res_j=col+dj
                if(not is_inside_board(res_i, res_j)):
                    continue
                val = self.get_value(res_i, res_j)

                if(not (res_i, res_j) in coords and val != region_number and isinstance(val, int)):
                    surrounding.add(val)

        return surrounding


    def get_value(self, row:int, col:int, grid=None):
        if(grid is None):
            return self.grid[row][col]
        return grid[row][col]

    def has_piece(self, row:int, col: int):
        type = self.get_value(row, col)
        return not isinstance(type, int) and type != 'X'

    def is_region_filled(self, region:int):
        return region in self.filled


    @staticmethod
    def parse_instance():
        """Lê o test do standard input (stdin) que é passado como argumento
        e retorna uma instância da classe Board.
        """

        grid = []
        global board_rows
        global board_cols
        global regions
        global borders
        global num_regions
        global neighbors
        global original

        for i, line in enumerate(stdin):
            line = line.strip()
            if not line:
                continue
            row = list(map(int, line.split()))
            grid.append(row)  # Save the row in the grid
            for j, value in enumerate(row):
                while len(regions) <= value:
                    regions.append(set())
                regions[value].add((i, j))

        original =  grid
        board_rows = len(grid)
        board_cols = len(grid[0]) if board_rows > 0 else 0

        borders = [set() for _ in range(len(regions))]

        # Directions: up, down, left, right
        dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        for region_number, coords in enumerate(regions):
            for i, j in coords:
                current_region = grid[i][j]
                for di, dj in dirs:
                    ni, nj = i + di, j + dj
                    if 0 <= ni < board_rows and 0 <= nj < board_cols:
                        neighbor_region = grid[ni][nj]
                        if neighbor_region != current_region:
                            borders[region_number].add((i, j))
                            break  # No need to check further directions for this cell

        num_regions = len(regions)-1

        conflicts=  [[] for _ in range(len(regions))]

        board = Board(grid, set(), set(), [], conflicts)
        actions = get_all_actions(board)
        board.actions = actions

        neighbors= [set() for _ in range(len(regions))]
        for region in range(1,num_regions+1):
            neighbors[region] = board.adjacent_regions(region)

        
        


        # print_actions(actions)
        # exit()
        return board



class NuruominoState:
    state_id = 0

    def __init__(self, board: Board):
        self.board = board
        self.id = NuruominoState.state_id
        NuruominoState.state_id += 1

    def __lt__(self, other):
        """ Este método é utilizado em caso de empate na gestão da lista
        de abertos nas procuras informadas. """
        return self.id < other.id





def get_all_actions(board):
    actions = [[] for _ in range(0, num_regions +1)]
    filled = board.filled

    for region_number, region_coor_list in enumerate(regions):
        if(region_number==0):
            continue
        # if region already has a piece skip to next region
        if(region_number in filled):
            # print("already filled TODO REMOVE")
            continue


        region_actions = []

        for region_row, region_col in region_coor_list:
            # TODO later check region size of 4

            for piece_name, piece_variations in all_pieces.items():

                for default_piece_coors, default_blocker_coors in piece_variations:
                    piece_coors, valid1 = translate_piece(default_piece_coors, region_row, region_col)
                    if(not valid1):
                        # print("unhable to translate 1 TODO REMOVE")
                        continue

                    blocker_coors, valid2 = translate_piece(default_blocker_coors, region_row, region_col)
                    if(not valid2):
                        # print("unhable to translate 2 TODO REMOVE")
                        continue

                    if(board.can_put_piece(region_number, piece_name, piece_coors, blocker_coors)):
                        region_actions.append((region_number, piece_name, piece_coors, blocker_coors))
                    # else:
                    #     print("cant put piece TODO REMOVE : ", piece_name)

        actions[region_number] = region_actions

    return actions








# recal actions that belong to region surrounding placed REGION
def get_partial_actions(board, placed_coords, placed_region):

    reduced_regions = set()
    new_actions = [[] for _ in range(0, num_regions +1)]

    affected = neighbors[placed_region]

    for region_number, region_actions in enumerate(board.actions):
        if(region_number == 0):
            continue
        if(region_number == placed_region):
            continue

        new_region_actions = []


        if(region_number in affected):
            for (_, piece_letter, coordinates_to_fill, coordinates_to_block) in region_actions:
                if(board.can_keep_piece(region_number, piece_letter, coordinates_to_fill, coordinates_to_block)):
                    new_region_actions.append((region_number, piece_letter, coordinates_to_fill, coordinates_to_block))
                # new code, add region that lost actions to the list of reduced_regions
                else:
                    reduced_regions.add(region_number)
                continue
        else:
            new_region_actions = region_actions


        new_actions[region_number] = new_region_actions



    return new_actions, reduced_regions



class Nuruomino(Problem):
    def __init__(self, board: Board):
        """O construtor especifica o estado inicial."""
        self.initial = NuruominoState(board)

    def actions(self, state: NuruominoState):
        """Retorna uma lista de ações que podem ser executadas a
        partir do estado passado como argumento.
        action = (region_number, piece_letter, coordinates_to_fill, coordinates_to_block)
        """
        global target_action
        global is_backtracking
        board = state.board
        filled = board.filled
        actions_by_region = board.actions

        if(is_backtracking):
            if(board.last_placed == target_action):
                is_backtracking=False
                target_action=[]
            return []


        # get list of possible actions for every unfilled region
        unfilled_actions = [
            (region_number, actions_by_region[region_number])
            for region_number in range(1, num_regions+1)
            if region_number not in filled
        ]

        impossible_region=0

        for reg_num, actions in unfilled_actions:
            if len(actions) == 0:
                impossible_region=reg_num
                break

        if(impossible_region!=0):
            target_action=board.conflicts[impossible_region].pop()
            
            # if the action was the  privious no need to enter backtrack mode
            if(target_action==board.last_placed):
                return []
            
            #is_backtracking=True
            #print("this action made impossible:", target_action)
            return []


        if unfilled_actions:
            _, min_action_list = min(unfilled_actions, key=lambda x: len(x[1]))
            return min_action_list
        else:
            return []
        


    def result(self, state: NuruominoState, action):
        """Retorna o estado resultante de executar a 'action' sobre
        'state' passado como argumento. A ação a executar deve ser uma
        das presentes na lista obtida pela execução de
        self.actions(state)."""

        oldBoard = state.board

        # copy grid, placed and filled
        newGrid = [row[:] for row in oldBoard.grid]
        newFilled = oldBoard.filled.copy()
        newPlaced = [set((x, y) for (x, y) in inner) for inner in oldBoard.placed]
        (region, piece, coordinates, blockers) = action

        #place piece
        for r, c in coordinates:
            newGrid[r][c] = piece

        # place blockers
        for r, c in blockers:
            newGrid[r][c] = 'X'
            continue

        # update list of filled regions
        newFilled.add(region)

        # update list of placed pieces
        newPlaced.append(coordinates)

        # new conflicts are the same as the old ones plus the new ones
        new_conflicts=  [row[:] for row in oldBoard.conflicts]

        # add action [(),(),(),()] to all the regions that lost actions on this turn

        board = Board(newGrid, newFilled, newPlaced, oldBoard.actions, new_conflicts)

        resuslt_islands = add_to_islands(oldBoard.islands, region, coordinates)
        board.islands = resuslt_islands

        # reduced regions are the regions that lost possible actions beacuse of the action
        # effectuated on this result
        actions, reduced_regions = get_partial_actions(board, coordinates, region)
        board.actions = actions



        (_,_, bad_action, _) = action
        for reduced in reduced_regions:
            # on the region "reduced" apend the "bad_action"
            board.conflicts[reduced].append(bad_action)


        # print_board_conflicts(board.conflicts)
        board.last_placed=bad_action

        # print_colored_matrix_with_piece(board.grid, coordinates)
        return NuruominoState(board)


    def goal_test(self, state: NuruominoState):
        """Retorna True se e só se o estado passado como argumento é
        um estado objetivo. Deve verificar se todas as posições do tabuleiro
        estão preenchidas de acordo com as regras do problema."""

        # print("testing solution : ")
        # print_colored_matrix(state.board.grid)
        # print()


        #  state.board.filled == total number of regions     a.k.a ONLY WHEN ALL REGIONS FILLED
        if(len(state.board.filled) != num_regions):
            return False

        # res = are_all_components_connected(state.board.placed)

        # if(res):
        #     print("OOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOOO")
        #     print_colored_matrix(state.board.grid)
        #     isolated = exists_isolated_island(state.board.islands, state.board.filled, state.board.grid)
        #     print("RES: ", res, " ISOLATED: ", isolated)

        # return are_all_components_connected(state.board.placed)

        return not exists_isolated_island(state.board.islands, state.board.filled, state.board.grid)
        




    def h(self, node: Node):
        """Função heuristica utilizada para a procura A*."""


        sum = 0
        for region_actions in node.state.board.actions:
            sum += len(region_actions)
        return sum        # quanto menos acoes mais perto da solucao ou de falhar





def main():
    board = Board.parse_instance()
    # print_colored_numbers(board.grid)
    #print_colored_matrix(board.grid)

    problem = Nuruomino(board)

    goal_node = greedy_search(problem)

    print_merged_grid(goal_node.state.board.grid, original)



    # print("Is goal?", problem.goal_test(goal_node.state))
    # print_colored_matrix_with_piece(goal_node.state.board.grid, [])
    # print_colored_matrix(goal_node.state.board.grid)

    # initial = problem.initial

    # actions = problem.actions(initial)

    # print("actions")
    # display_actions(actions)








if __name__ == "__main__":
    main()

