# Example file showing a basic pygame "game loop"
import pygame
from engine import Camera, Object
from Tilemap import *
from pathlib import Path
from WFC import Manager

def add_tile(manager: Manager, time, wait_time):
    if time&wait_time == 0:
        ret = manager.find_min_uncollapsed()
        if(ret != None):
            r, c = ret
            if manager.collapse(r, c) != -1:
                manager.tilemap.draw_tile(r, c, manager.idx_to_tile[manager.grid[r][c].integer.bit_length()-1])
            else:
                print("restarted")
            return False
        else:
            print("finished")
            return True
    
def game_loop(args_dict: dict):
    return add_tile(args_dict["manager"], args_dict["time"], 1)

def main():
    # pygame setup
    pygame.init()
    screen_size = (1280, 720)
    screen = pygame.display.set_mode(screen_size)
    clock = pygame.time.Clock()
    running = True
    L = 16
    camera = Camera(pygame.Vector2(0,0), pygame.Vector2(screen_size[0], screen_size[1]))
    tilemap = Tilemap(Vector2((1280-L*int(720/L))/2,0), L, L, 100, "grass")
    tilemap.draw_tileMap()
    objs = [tilemap]
    manager = Manager(L, L, tilemap)
    time = 0
    camera.focus_on(tilemap)
    mousedown = False
    finished = False

    while running:
        # poll for events
        # pygame.QUIT event means the user clicked X to close your window
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEWHEEL:
                mouse_pos = pygame.Vector2(pygame.mouse.get_pos())
                if event.y > 0:
                    camera.zoom_fun(1.1, mouse_pos)
                elif event.y < 0:
                    camera.zoom_fun(0.9, mouse_pos)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mousedown = True
                pygame.mouse.get_rel()
                
            elif event.type == pygame.MOUSEBUTTONUP:
                mousedown = False

            if mousedown:
                rel = Vector2(pygame.mouse.get_rel())
                camera.moveTo(camera.position - rel/camera.zoom)
            
        if(not finished):
            finished = game_loop({
                "tilemap": tilemap,
                "manager": manager,
                "time": time
            })
        # fill the screen with a color to wipe away anything from last frame
        screen.fill("black")

        camera.draw_surface(objs, screen)

        # flip() the display to put your work on screen
        pygame.display.flip()

        time+=clock.tick(60)  # limits FPS to 60

    pygame.quit()

main()

