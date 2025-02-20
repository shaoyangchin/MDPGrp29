from enum import Enum
from itertools import permutations
import multiprocessing as mp
from typing import List
from shared.position import Coordinate_Vector
from algorithms.astar import AStar
import logging
from battleground.map import Map
import time
import heapq

MAX_ASTAR_F_COST = 99999

logger = logging.getLogger('HAMILTONIAN PATH')

def _permutate(n: int, start_from_zero: bool) -> List[List[int]]:
    if start_from_zero:
        return [perm for perm in permutations(range(n)) if perm[0] == 0]
    return list(permutations(range(n)))

class AlgoType(Enum):
    EXHAUSTIVE_ASTAR = "Exhaustive Astar"

class SearchProcess(mp.Process):
    def __init__(
        self,
        coord_vector: List["Coordinate_Vector"],
        astar: AStar,
        todo: mp.Queue,
        done: mp.Queue,
        i: int,
        algo_type: AlgoType
    ):
        super().__init__()
        self.astar = astar
        self.coord_vector = coord_vector
        self.todo = todo
        self.done = done
        self.i = i
        self.algo_type = algo_type
        logger.info(f'Spawning P{i}')
    
    def _search(
        self,
        start: int,
        end: int
    ) -> float:
        
        logger.info(f'P{self.i} start search {start, end}')

        # match (self.algo_type):
        #     case AlgoType.EXHAUSTIVE_ASTAR:
        if self.algo_type == AlgoType.EXHAUSTIVE_ASTAR:    
            path = self.astar.search(self.coord_vector[start], self.coord_vector[end])
            return path[-1].f if path else MAX_ASTAR_F_COST
    
    def run(self):
        while 1:
            try:
                start, end = self.todo.get()
                self.done.put((start, end, self._search(start, end)))
            except:
                logger.info(f'P{self.i} finished')
                print(f'P{self.i} finished')
                return

class HamiltonianSearch:
    def __init__(
            self,
            map: "Map",
            source: "Coordinate_Vector",
            algo_type: AlgoType,
            n: int = 8
    ):
        self.astar = AStar(map)
        self.source = source
        self.coord_vector_list = [source] + [o.robot_coord_vector() for o in map.obstacles]
        self.n = n
        self.algo_type = algo_type
    
    def search(self, top_n: int = 3):
        print("----- Start Hamiltonian Search -----")
        start = time.time()
        n = len(self.coord_vector_list)
        m = int(n*n - n - (n-1))
        perms = _permutate(n, True)
        print(f"this is permutations: {len(perms)}")
        edges = [[0 for _ in range(n)] for _ in range(n)]
        todo = mp.Queue()
        done = mp.Queue()


        for r in range(n):
            for c in range(n):
                if r != c and c != 0:
                    todo.put((r,c))

        for i in range(self.n):
            p = SearchProcess(self.coord_vector_list, self.astar, todo, done, i, self.algo_type)
            p.daemon = True
            p.start()
        

        while m:
            r, c, f = done.get()
            edges[r][c] = f
            logger.info(f'{r} -> {c} ({f})')
            m -= 1
        
        logger.info(f'Adj list completed in {time.time() - start} s')
        print(f'Adj list completed in {time.time() - start} s')

        start2 = time.time()
        h = []

        # for i, perm in enumerate(perms):
        #     h = [(sum(edges[perm[i]][perm[i + 1]] for i in range(n - 1)), perm) for perm in perms]
        #     heapq.heapify(h)

        h = [(sum(edges[perm[i]][perm[i + 1]] for i in range(n - 1)), perm) for perm in perms]
        heapq.heapify(h)

        
        loc_mn_path = []
        loc_mn_f = float('inf')
        min_perm = []
        for _ in range(min(top_n, len(h))):
            path = []
            prev = self.coord_vector_list[0]
            cost, perm = heapq.heappop(h)
            f = 0
            logger.info(f'Calculating path for {perm}')
            print(f'Calculating path for {perm}')

            for i in range(1,n):
                segment = self.astar.search(prev, self.coord_vector_list[perm[i]])

                if segment:
                    path.append(segment)
                    prev = segment[-1].coord_vec
                    f += segment[-1].f
                else:
                    f += MAX_ASTAR_F_COST
                
                if f > loc_mn_f:
                    break

            if f < loc_mn_f:
                loc_mn_f = f
                loc_mn_path = path
                min_perm = perm

            if f < MAX_ASTAR_F_COST:
                print("f < MAX_ASTAR_F_COST")
                print(f'Time (pathfinding) {time.time() - start2} s')
                print(f'Total runtime {time.time() - start} s')
                return perm, path
            
            print(f'Time (pathfinding) {time.time() - start2} s')
            print(f'Total runtime {time.time() - start} s')
            
        return min_perm, loc_mn_path
