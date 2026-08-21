from pygame import Vector2, Surface, transform
class Object():
    def __init__(self, position:Vector2, size: Vector2, image: Surface, draw_out_of_bounds: bool = False):
        self.position = position
        self.size = size
        self.width = size.x
        self.height = size.y
        self.original_image = image
        self.scaled_image = None
        self.cached_zoom = None 
        self.draw_out_of_bounds = draw_out_of_bounds
        self.dirty = True
        
        
    def draw(self, position: Vector2, zoom, surface: Surface):
        if self.cached_zoom != zoom or self.dirty:
            scaled_width = int(self.width * zoom)
            scaled_height = int(self.height * zoom)
            self.scaled_image = transform.scale(self.original_image, (scaled_width, scaled_height))
            self.cached_zoom = zoom
            self.dirty = False
        surface.blit(self.scaled_image, position)
        

class Camera():
    def __init__(self, position: Vector2, screen_size: Vector2):
        self.position = position #top left corner like pygame standards
        self.screen_size = screen_size        
        self.zoom = 1

    def moveTo(self, to: Vector2):
        self.position = to

    def zoom_fun(self, n, mouse_pos):
        anchor = self.screen_to_world_point(mouse_pos)
        self.zoom *= n
        #this comes from screen_point = (world_point - camera_pos) * self.zoom, solved for camera_pos
        self.position = anchor - mouse_pos/self.zoom

    def world_to_screen_point(self, world_point:Vector2) ->Vector2:
        return (world_point - self.position) * self.zoom

    def screen_to_world_point(self, screen_point):
        return self.position + screen_point/self.zoom

    def __draw_obj(self, obj: Object, surface: Surface): 
        draw_position = self.world_to_screen_point(obj.position)
        obj.draw(draw_position, self.zoom, surface)

    def is_visible(self, object: Object):
        visible_width = self.screen_size.x / self.zoom
        visible_height = self.screen_size.y / self.zoom
        return (object.position.x + object.width > self.position.x and
                object.position.x < self.position.x + visible_width and
                object.position.y + object.height > self.position.y and
                object.position.y < self.position.y + visible_height)

    def draw_surface(self, objs: list[Object], surface: Surface):
        for obj in objs:
            if(self.is_visible(obj) or obj.draw_out_of_bounds):
                self.__draw_obj(obj, surface)

    def focus_on(self, object: Object):
        self.zoom = min(self.screen_size.x/object.width, self.screen_size.y/object.height)
        visible_size = self.screen_size/self.zoom
        self.position = object.position + object.size/2 - visible_size/2