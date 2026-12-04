import pygame
import random
import math
pygame.init()
print(pygame.version.ver)
clock = pygame.time.Clock()
sens = 5
speed = 1
WIDTH = 1000
HEIGHT = 800
NEAR = 0.1
window = pygame.display.set_mode((WIDTH,HEIGHT))
window.fill((0,0,0))
pygame.display.set_caption("cube game")
def scale_number(val, old_min, old_max, new_min=0, new_max=math.pi*2):
    if old_max == old_min:
        return new_min
    return (((val - old_min) * (new_max - new_min)) / (old_max - old_min)) + new_min
def clip_near(points):
    clipped = []
    for i in range(len(points)):
        a = points[i]
        b = points[(i + 1) % len(points)]
        a_in = a[2] >= NEAR
        b_in = b[2] >= NEAR
        if a_in:
            clipped.append(a)
        if a_in != b_in:
            t = (NEAR - a[2]) / (b[2] - a[2])
            clipped.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, NEAR))
    return clipped
class Vertex:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
        self.origin_x = self.x
        self.origin_y = self.y
        self.origin_z = self.z
        self.projected_x = (x * 300)/(z+0.001)
        self.projected_y = (y * 300)/(z+0.001)
        self.screen_x = int(self.projected_x + (WIDTH / 2))
        self.screen_y = int(self.projected_y + (HEIGHT / 2))
    def project(self):
        distance = self.z
        if distance == 0:
            distance = 0.01
        elif distance < 0:
            return True
        self.projected_x = (self.x * 300)/distance
        self.projected_y = (self.y * 300)/distance
        self.screen_x = int(self.projected_x + (WIDTH / 2))
        self.screen_y = int(self.projected_y + (HEIGHT / 2))
        return False
class Edge:
   def __init__(self, vertex_1, vertex_2):
       self.vertex_1 = vertex_1
       self.vertex_2 = vertex_2
class Face:
    def __init__(self, vertex_1_pos, vertex_2_pos, vertex_3_pos,color):
        self.vertex_1 = Vertex(vertex_1_pos[0],vertex_1_pos[1],vertex_1_pos[2])
        self.vertex_2 = Vertex(vertex_2_pos[0],vertex_2_pos[1],vertex_2_pos[2])
        self.vertex_3 = Vertex(vertex_3_pos[0],vertex_3_pos[1],vertex_3_pos[2])
        self.vertices = [self.vertex_1,self.vertex_2,self.vertex_3]
        self.edge_1 = Edge(self.vertex_1,self.vertex_2)
        self.edge_2 = Edge(self.vertex_2,self.vertex_3)
        self.edge_3 = Edge(self.vertex_3,self.vertex_1)
        if color[0] or color[1] or color[2]:
            self.base_color_R = color[0]
            self.base_color_G = color[1]
            self.base_color_B = color[2]
        else:
            self.base_color_R = random.randint(1,255)
            self.base_color_G = random.randint(1,255)
            self.base_color_B = random.randint(1,255)
        self.mean_x = (self.vertex_1.x + self.vertex_2.x + self.vertex_3.x)/3 
        self.mean_y = (self.vertex_1.y + self.vertex_2.y + self.vertex_3.y)/3
        self.mean_z = (self.vertex_1.z + self.vertex_2.z + self.vertex_3.z)/3 
    def update(self,transformations):
        cos_a = math.cos(transformations[1][1])
        sin_a = math.sin(transformations[1][1])
        for vertex in self.vertices:
            world_x = vertex.origin_x + transformations[0][0]
            world_y = vertex.origin_y + transformations[0][1]
            world_z = vertex.origin_z + transformations[0][2]
            vertex.x = (world_x * cos_a) - (world_z * sin_a)
            vertex.y = world_y
            vertex.z = (world_x * sin_a) + (world_z * cos_a)
        self.mean_x = (self.vertex_1.x + self.vertex_2.x + self.vertex_3.x)/3 
        self.mean_y = (self.vertex_1.y + self.vertex_2.y + self.vertex_3.y)/3
        self.mean_z = (self.vertex_1.z + self.vertex_2.z + self.vertex_3.z)/3 
        if self.mean_z == 0:
            self.mean_z = 0.01
    def draw(self):
        clipped = clip_near([(vertex.x, vertex.y, vertex.z) for vertex in self.vertices])
        if len(clipped) < 3:
            return
        points = []
        for point in clipped:
            vertex = Vertex(point[0],point[1],point[2])
            points.append((vertex.screen_x, vertex.screen_y))
        pygame.draw.polygon(window,(self.base_color_R,self.base_color_G,self.base_color_B),points)
class SquareFace:
    def __init__(self, corner_1, corner_2, corner_3, corner_4, color):
        self.corner_1 = corner_1
        self.corner_2 = corner_2
        self.corner_3 = corner_3
        self.corner_4 = corner_4
        self.color = color
        self.face_1 = Face(corner_1, corner_2, corner_3, color)
        self.face_2 = Face(corner_4, corner_3, corner_2, color)
        self.mean_x = (self.face_1.mean_x + self.face_2.mean_x)/2
        self.mean_y = (self.face_1.mean_y + self.face_2.mean_y)/2
        self.mean_z = (self.face_1.mean_z + self.face_2.mean_z)/2
    def update(self, transformations):
        self.face_1.update(transformations)
        self.face_2.update(transformations)
        self.mean_x = (self.face_1.mean_x + self.face_2.mean_x)/2
        self.mean_y = (self.face_1.mean_y + self.face_2.mean_y)/2
        self.mean_z = (self.face_1.mean_z + self.face_2.mean_z)/2
    def draw(self):
        if self.face_1.mean_z > self.face_2.mean_z:
            self.face_1.draw()
            self.face_2.draw()
        else:
            self.face_2.draw()
            self.face_1.draw()
class Cube:
    def __init__(self, corners, edge_length, colors):
        self.corners = corners
        self.colors = colors
        self.edge_length = edge_length
        self.square_1 = SquareFace(corners[0], [corners[0][0], corners[0][1] + edge_length, corners[0][2]], [corners[0][0] + edge_length, corners[0][1], corners[0][2]], [corners[0][0] + edge_length, corners[0][1] + edge_length, corners[0][2]], colors[0])
        self.square_2 = SquareFace(corners[1], [corners[1][0], corners[1][1] - edge_length, corners[1][2]], [corners[1][0] - edge_length, corners[1][1], corners[1][2]], [corners[1][0] - edge_length, corners[1][1] - edge_length, corners[1][2]], colors[1])
        self.square_3 = SquareFace(corners[0], [corners[0][0], corners[0][1], corners[0][2] + edge_length], [corners[0][0], corners[0][1] + edge_length, corners[0][2]], [corners[0][0], corners[0][1] + edge_length, corners[0][2] + edge_length], colors[2])
        self.square_4 = SquareFace(corners[1], [corners[1][0], corners[1][1], corners[1][2] - edge_length], [corners[1][0], corners[1][1] - edge_length, corners[1][2]], [corners[1][0], corners[1][1] - edge_length, corners[1][2] - edge_length], colors[3])
        self.square_5 = SquareFace(corners[0], [corners[0][0] + edge_length, corners[0][1], corners[0][2]], [corners[0][0], corners[0][1], corners[0][2] + edge_length], [corners[0][0] + edge_length, corners[0][1], corners[0][2] + edge_length], colors[4])
        self.square_6 = SquareFace(corners[1], [corners[1][0] - edge_length, corners[1][1], corners[1][2]], [corners[1][0], corners[1][1], corners[1][2] - edge_length], [corners[1][0] - edge_length, corners[1][1], corners[1][2] - edge_length], colors[5])
        self.square_faces = [self.square_1,self.square_2,self.square_3,self.square_4,self.square_5,self.square_6]
        self.mean_x = (sum(square_face.mean_x for square_face in self.square_faces))/6
        self.mean_y = (sum(square_face.mean_y for square_face in self.square_faces))/6
        self.mean_z = (sum(square_face.mean_z for square_face in self.square_faces))/6
        self.collected = False
    def draw(self, transformations):
        if not self.collected:
            for square_face in self.square_faces:
                square_face.update(transformations)
                self.mean_x = (sum(square_face.mean_x for square_face in self.square_faces))/6
            self.mean_y = (sum(square_face.mean_y for square_face in self.square_faces))/6
            self.mean_z = (sum(square_face.mean_z for square_face in self.square_faces))/6
            sorted_square_faces = sorted(self.square_faces, key=lambda square_face: square_face.mean_z,reverse=True)
            for square_face in sorted_square_faces:
                square_face.draw()
    def collect(self):
        self.collected = True
object_1 = Cube([[0,0,0], [10,10,10]], 10, [[255,60,60],[60,255,60],[60,60,255],[255,255,60],[255,60,255],[60,255,255]])
object_2 = Cube([[20,0,10],[30,10,20]], 10, [[255,60,60],[60,255,60],[60,60,255],[255,255,60],[255,60,255],[60,255,255]])
objects = [object_1,object_2]
origin_transformations = [[0,0,0],[0,0,0]]
points = 0
def update_objects(transformations):
    sorted_objects = sorted(objects, key=lambda object: object.mean_z,reverse=True)
    for object in sorted_objects:
        object.draw(transformations)
def check_collection(object_list):
    global points
    for object in object_list:
        if not object.collected and (abs(((object.mean_x)**2)+((object.mean_z)**2)) <= 50):
            object.collect()
            points += 1
while True:
    print(points)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            quit(0)
    keys = pygame.key.get_pressed()
    sin_a = math.sin(origin_transformations[1][1])
    cos_a = math.cos(origin_transformations[1][1])
    if keys[pygame.K_d]:
        origin_transformations[1][1] += scale_number(sens,0,360,0,math.pi*2)
    if keys[pygame.K_a]:
        origin_transformations[1][1] -= scale_number(sens,0,360,0,math.pi*2)   
    if keys[pygame.K_w]:
        origin_transformations[0][0] -= sin_a * speed
        origin_transformations[0][2] -= cos_a * speed
    if keys[pygame.K_s]:
        origin_transformations[0][0] += sin_a * speed
        origin_transformations[0][2] += cos_a * speed
    if keys[pygame.K_e]:
        origin_transformations[0][0] -= cos_a * speed
        origin_transformations[0][2] += sin_a * speed
    if keys[pygame.K_q]:
        origin_transformations[0][0] += cos_a * speed
        origin_transformations[0][2] -= sin_a * speed
    window.fill((0,0,0))
    update_objects(origin_transformations)
    check_collection(objects)
    pygame.display.flip()
    clock.tick(60)