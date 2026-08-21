from engine import Object
from pygame import Vector2, Surface, transform, image
import json
from pathlib import Path 

class Tile():
    def __init__(self, image: Surface, name: str, sockets: dict, weight):
        self.image = image
        self.name = name
        self.sockets = sockets
        self.weight = weight

class Tilemap(Object):
    def __init__(self, position, rows, cols, tile_size, base_name: str):
        self.rows = rows
        self.cols = cols
        self.tile_size = tile_size
        self.tiles_dict = {} #{name: Tile}
        self.tiles = []
        self.base_name = base_name
        self.import_Tiles(base_name)
        size = Vector2(cols*self.tile_size, rows*self.tile_size)
        image = Surface((size.x, size.y))
        super().__init__(position, size, image, True)

    def import_Tiles(self, base_name: str):
        src = Path(__file__).resolve().parent
        json_dict = json.loads((src.parent/"config"/"tiles_config.json").read_text())
        names = [name for name in json_dict]
        for name in names:
            for rotation in json_dict[name]["rotations"]:
                name_dot_jpeg = json_dict[name]["file"] 
                print(f"importing {name_dot_jpeg}")
                surface = image.load(str(src.parent/"assets"/"tiles"/(name_dot_jpeg)))
                tranformed_surface = transform.scale(surface, (self.tile_size, self.tile_size))
                tranformed_surface = transform.rotate(tranformed_surface, rotation)
                #{direction:set of sockets}. Sets instead of lists to use isdisjoint
                sockets = {direction:set(json_dict[name]["sockets"][direction]) for direction in json_dict[name]["sockets"]}
                self._rotate_socket(sockets, rotation)
                #a tile with 4 rotations will appear twice as much as a tile with 2 rotations, so I normalize based on the number of rotations
                weight = json_dict[name]["weight"]/len(json_dict[name]["rotations"])
                self.tiles_dict[f"{name}_{rotation}"] = Tile(tranformed_surface, f"{name}_{rotation}", sockets, weight)

        for row in range(self.rows):
                    temp = []
                    for col in range(self.cols):
                        temp.append(self.tiles_dict[f"{base_name}_0"])
                    self.tiles.append(temp)

    def _rotate_socket(self, sockets, degrees):
        num = int(degrees/90)
        for i in range(num):
            N = sockets["N"]
            sockets["N"] = sockets["E"]
            sockets["E"] = sockets["S"]
            sockets["S"] = sockets["W"]
            sockets["W"] = N

    def insert_tile(self, tile_name:str, row, col):
        self.tiles[row][col] = self.tiles_dict[tile_name]
        #not calling draw_tile because the point of using blits int draw_tilemap is not blitting every single tile
        #the approach is supposed to be calling insert_tile as many times as needed then calling draw_tileMap once

    def draw_tileMap(self):
        blits_list = []
        for row in range(self.rows):
            for col in range(self.cols):
                y = row*self.tile_size
                x = col*self.tile_size
                blits_list.append((self.tiles[row][col].image, (x,y)))
        self.original_image.blits(blits_list)
        self.dirty = True

    def clear(self):
        for r in range(self.rows):
            for c in range(self.cols):
                self.insert_tile(self.base_name, r, c)
        self.draw_tileMap()

    #use only if you need to draw 1 tile at a time
    def draw_tile(self, row, col, tile_name: str):
        self.insert_tile(tile_name, row, col)
        x = col*self.tile_size 
        y = row*self.tile_size
        self.original_image.blit(self.tiles_dict[tile_name].image, (x, y))
        self.dirty = True
    