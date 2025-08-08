import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import random

# Create 1000 cubes with random positions
NUM_CUBES = 1000

vertices = [
    [1, 1, -1],
    [1, -1, -1],
    [-1, -1, -1],
    [-1, 1, -1],
    [1, 1, 1],
    [1, -1, 1],
    [-1, -1, 1],
    [-1, 1, 1]
]

edges = [
    (0,1), (1,2), (2,3), (3,0),
    (4,5), (5,6), (6,7), (7,4),
    (0,4), (1,5), (2,6), (3,7)
]

class Cube:
    def __init__(self):
        self.x = random.uniform(-50, 50)
        self.y = random.uniform(-50, 50)
        self.z = random.uniform(-100, -10)
        self.rx = random.random()
        self.ry = random.random()
        self.rz = random.random()
        self.angle = 0

    def draw(self):
        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glRotatef(self.angle, self.rx, self.ry, self.rz)

        glBegin(GL_LINES)
        for edge in edges:
            for vertex in edge:
                glVertex3fv(vertices[vertex])
        glEnd()
        glPopMatrix()
        self.angle += 1

def stress_render():
    pygame.init()
    display = (800, 600)
    pygame.display.set_mode(display, DOUBLEBUF|OPENGL)
    glEnable(GL_DEPTH_TEST)
    gluPerspective(45, (display[0]/display[1]), 0.1, 500.0)
    glTranslatef(0.0, 0.0, -50)

    cubes = [Cube() for _ in range(NUM_CUBES)]

    try:
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

            glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
            for cube in cubes:
                cube.draw()

            pygame.display.flip()
            # No sleep = max GPU usage
    except KeyboardInterrupt:
        print("User interrupted. Exiting...")
        pygame.quit()

if __name__ == "__main__":
    stress_render()
