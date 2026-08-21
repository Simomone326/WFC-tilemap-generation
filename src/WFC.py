from pygame import Surface
from pathlib import Path
import json
from Index_bitarray import Index_bitarray
from Tilemap import Tilemap, Tile
from math import log2
from collections import deque
import random
"""
there exists an optimization for the entropy calculation that calculates the updated weight in O(1) instead of O(N),
where N is the number of possible tiles in that cell, but that's useful when you have thousands of possible cells
(which happens when you get the tiles from a sample image instead of manually drawing them) while I only have 15, so 
in this case it would just be over-engineering the algorithm for next to zero improvements in performance
"""

class Manager():
    def __init__(self, rows, cols, tilemap:Tilemap):
        src = Path(__file__).resolve().parent
        self.tiles_config = json.loads((src.parent/"config"/"tiles_config.json").read_text())
        self.rows = rows
        self.cols = cols
        self.tilemap = tilemap
        self.tiles_list = list(self.tilemap.tiles_dict.keys())
        self.tile_to_idx = {name: i for i, name in enumerate(self.tiles_list)}
        self.idx_to_tile = {i: name for i, name in enumerate(self.tiles_list)}
        #for efficiency, instead of a 3d array of tiles, I used a 2d array of integers, each representing a list through bitwise operations
        self.grid = [[Index_bitarray(bitnum=len(self.tilemap.tiles_dict)) for i in range(cols)] for j in range(rows)]
        self.weights = {name:tilemap.tiles_dict[name].weight for name in self.tilemap.tiles_dict}
        self.weights_grid = self._init_weights_grid()
        self.neighbours = self._init_neighbours()

    def _init_weights_grid(self):
        s = sum(list(self.weights.values()))
        entropy = 0
        for value in self.weights.values():
            entropy+=(value/s)*log2(value/s)
        entropy = -entropy
        return [[entropy for i in range(self.cols)] for j in range(self.rows)]

    """def _init_neighbours(self):
        #I can save the neighbours using a bitarray too: {name: Index_bitarray}
        neighbours = {}
        for name in self.tiles_config:
            temp = {}
            for direction in self.tiles_config[name]["neighbours"]:
                temp[direction] = Index_bitarray(init_as_ones=False, bitnum=len(self.tiles_config))
                for neighbour in self.tiles_config[name]["neighbours"][direction]:
                    temp[direction].add(self.tile_to_idx[neighbour])
            neighbours[name] = temp
        return neighbours"""

    def _init_neighbours(self):
        #I can save the neighbours using a bitarray too: {name: Index_bitarray}
        neighbours = {}
        socket_borders = {"N": "S", "S": "N", "E": "W", "W": "E"} 
        #for each tile T, look at every other tile (T included) to see if they can share a border, one direction at a time
        for name in self.tilemap.tiles_dict:
            tile = self.tilemap.tiles_dict[name]
            tile_neighbours = {}
            for direction in tile.sockets:
                tile_neighbours[direction] = Index_bitarray(init_as_ones=False, bitnum=len(self.tilemap.tiles_dict))
                for other_name in self.tilemap.tiles_dict:
                    my_sockets = tile.sockets[direction]
                    other_tile = self.tilemap.tiles_dict[other_name]
                    others_sockets = other_tile.sockets[socket_borders[direction]]
                    #isdisjoint checks if two lists share at least one element
                    if not my_sockets.isdisjoint(others_sockets) or "any" in my_sockets or "any" in others_sockets:
                        tile_neighbours[direction].add(self.tile_to_idx[other_tile.name])
            neighbours[name] = tile_neighbours


        return neighbours

    def collapse(self, row, col, p=True):
        integer = self.grid[row][col].integer
        #it shouldn't collapse an empty tile in the first place as long as it's not manually called on one,
        #since propagate_wave would have already called restart if one was generated
        if integer==0:
            self.restart()
            return -1
        idxs = [i for i in range(integer.bit_length()) if (integer>>i)&1]
        weights = [self.weights[self.idx_to_tile[i]] for i in idxs]
        idx = random.choices(idxs, weights=weights, k=1)[0]
        self.grid[row][col].integer = 1<<idx
        if(p):
            queue = deque([(row, col)])
            state = self.propagate_wave(queue)
            if state==-1:
                self.restart()
                return -1
        if self.update_Surface() == -1:
            print("attempted to draw a tile with more than 1 candidate, collapsing...")
            return -1
        return 0

    def propagate_wave(self, queue: deque):
        #recalculate weights of this tile -> change weights of neighbours and add them to queue -> repeat for element at the start of the queue
        directions = {"N":(0,-1), "S":(0,1), "E":(1,0), "W":(-1,0)}
        while queue:
            row, col = queue.popleft()
            bitarr = self.grid[row][col]
            integer = bitarr.integer
            if integer==0:
                self.restart()
                return -1
            #Shannon entropy
            W_temp=0
            bitlength = integer.bit_length()
            for i in range(bitlength):
                W_temp += ((integer>>i)&1)*self.weights[self.idx_to_tile[i]] #0*weight if the candidate tile (integer>>i) has been excluded, otherwise 1*weight
            W=0
            for i in range(bitlength):
                if bitarr.is_index_1(i):
                    w = self.weights[self.idx_to_tile[i]]/W_temp #no need to do "((integer>>i)&1)*" since we already know it's =1 (the method above would lead to log2(0)) 
                    W+=-w*log2(w)
            self.weights_grid[row][col] = W
            #Calculate and change neighbours
            temp_neighbours = {d:0 for d in ["N", "S", "E", "W"]}
            for d in temp_neighbours.keys():
                for i in range(bitlength):
                    if(bitarr.is_index_1(i)):
                        temp_neighbours[d] |= self.neighbours[self.idx_to_tile[i]][d].integer #right side of |= are the nighbours, saved as an integer, of the tile of that iteration
                dx, dy = directions[d]
                neigh_row = row+dy
                neigh_col = col+dx
                if self._is_inside(neigh_row, neigh_col):
                    #this avoids updating and adding to the queue tiles that don't actually change, it would otherwise go in an infinite loop
                    old = self.grid[neigh_row][neigh_col].integer
                    new = old & temp_neighbours[d]
                    if old!= new:
                        self.grid[neigh_row][neigh_col].integer = new
                        queue.append((neigh_row, neigh_col))
        return 0

    def update_Surface(self):
        for r in range(self.rows):
            for c in range(self.cols):
                tile_int = self.grid[r][c].integer
                if tile_int & (tile_int-1) ==0:
                    idx = tile_int.bit_length()-1
                    self.tilemap.insert_tile(self.idx_to_tile[idx], r, c)
        return 0
        

    def _is_inside(self, row, col):
        rows = self.rows
        cols = self.cols
        return (0<=row<rows)and(0<=col<cols)
    
    def restart(self):
        print("restarting")
        self.weights_grid = self._init_weights_grid()
        self.grid = [[Index_bitarray(bitnum=len(self.tilemap.tiles_dict)) for i in range(self.cols)] for j in range(self.rows)]
        self.tilemap.clear()

    def find_min_uncollapsed(self) -> tuple:
        weights = self.weights_grid
        minrc = None
        minw = float('inf')
        for r in range(self.rows):
            for c in range(self.cols):
                #regarding the second condition: 10000 & 01111 == 0 but 10011 & 10010 != 0, this tells us if a cell was already collapsed so that it can be skipped
                if weights[r][c]<minw and (self.grid[r][c].integer & (self.grid[r][c].integer-1) != 0):
                    minrc = (r, c)
                    minw = weights[r][c]
        return minrc

