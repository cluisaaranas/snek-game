import pygame
import random
import math
pygame.init()
print(pygame.version.ver)
clock = pygame.time.Clock()
sens = 15
WIDTH = 800
HEIGHT = 600
window = pygame.display.set_mode((WIDTH,HEIGHT))
window.fill((0,0,0))
pygame.display.set_caption("something")
def scale_number(val, old_min, old_max, new_min=0, new_max=math.pi*2):
    if old_max == old_min:
        return new_min
    return (((val - old_min) * (new_max - new_min)) / (old_max - old_min)) + new_min
class Vertex:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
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
        self.color_R = 0
        self.color_G = 0
        self.color_B = 0
        self.mean_z = 0
    def update(self,transformations):
        for vertex in self.vertices:
            vertex.x += transformations[0][0]
            vertex.y += transformations[0][1]
            vertex.z += transformations[0][2]
            vertex.x = (vertex.x * math.cos(transformations[1][1])) - (vertex.z * math.sin(transformations[1][1]))
            vertex.z = (vertex.x * math.sin(transformations[1][1])) + (vertex.z * math.cos(transformations[1][1]))
            vertex.y = (vertex.y * math.cos(transformations[1][0])) - (vertex.z * math.sin(transformations[1][0]))
            vertex.z = (vertex.y * math.sin(transformations[1][0])) + (vertex.z * math.cos(transformations[1][0]))
        self.mean_z = (self.vertex_1.z + self.vertex_2.z + self.vertex_3.z)/3
        if self.mean_z == 0:
            self.mean_z = 0.01
        shadow = self.mean_z / 200
        shade = 0
        #int(shadow * 255)
        self.color_R = self.base_color_R - shade
        self.color_G = self.base_color_G - shade
        self.color_B = self.base_color_B - shade
        if self.color_R < 0:
            self.color_R = 0
        if self.color_G < 0:
            self.color_G = 0
        if self.color_B < 0:
            self.color_B = 0
    def draw(self,transformations):
        self.update(transformations)
        for vertex in self.vertices:
            if vertex.project():
                return
        pygame.draw.polygon(window,(self.color_R,self.color_G,self.color_B),[(self.vertex_1.screen_x, self.vertex_1.screen_y),(self.vertex_2.screen_x, self.vertex_2.screen_y),(self.vertex_3.screen_x, self.vertex_3.screen_y)])
def update_faces(world_transformations):
    for face in faces:
        for vertex in face.vertices:
            vertex.project()
    sorted_faces = sorted(faces, key=lambda face:(face.mean_z), reverse=True)
    for face in sorted_faces:
        face.draw(world_transformations)
face_1 = Face([0,0,0],[50,0,0],[0,50,0],[0,0,0])
face_2 = Face([50,50,0],[50,0,0],[0,50,0],[0,0,0])
face_3 = Face([0,0,0],[0,0,50],[0,50,50],[0,0,0])
face_4 = Face([0,0,0],[0,50,50],[0,50,0],[0,0,0])
faces = [face_1,face_2,face_3,face_4]
origin_transformations = [[0,0,0],[0,0,0]]
world_transformations = [[0,0,0],[0,0,0]]
while True:
    print(origin_transformations)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            quit(0)
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_d:
                world_transformations[1][1] += scale_number(1*sens,0,360,0,math.pi*2)
                origin_transformations[1][1] += scale_number(1*sens,0,360,0,math.pi*2)
            if event.key == pygame.K_a:
                world_transformations[1][1] -= scale_number(1*sens,0,360,0,math.pi*2)
                origin_transformations[1][1] -= scale_number(1*sens,0,360,0,math.pi*2)   
            if event.key == pygame.K_w:
                world_transformations[0][2] -= 10
                origin_transformations[0][2] -= 10
            if event.key == pygame.K_s:
                world_transformations[0][2] += 10
                origin_transformations[0][2] += 10
    window.fill((0,0,0))
    update_faces(world_transformations)
    world_transformations = [[0,0,0],[0,0,0]]
    pygame.display.flip()
    clock.tick(10)