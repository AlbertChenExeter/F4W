import os
import epanet.toolkit as en
from epanetmodel import *
from visualisationmodel import *

SCREEN_SIZE = (1600, 900)

from OpenGL.GL import *
from OpenGL.GLU import *

import pygame
from pygame.locals import *

import json
import random


def init():
    glEnable(GL_DEPTH_TEST)

    glShadeModel(GL_FLAT)
    glClearColor(0.0, 0.0, 0.0, 0.0)

    glEnable(GL_COLOR_MATERIAL)
    #glCullFace(GL_CCW)



current_model = None

def main():
    pygame.init()
    screen = pygame.display.set_mode(SCREEN_SIZE, HWSURFACE | OPENGL | DOUBLEBUF)

    init()

    ##load model
    current_model = EPAnetModel('inputs/WIS309_names_shortened.inp')

    visualisationModel = VisualisationModel(current_model)


    offsetX = 0
    offsetY = 0


    while True:

        for event in pygame.event.get():
            if event.type == QUIT:
                return
            if event.type == KEYUP and event.key == K_ESCAPE:
                return

        keys = pygame.key.get_pressed()  # checking pressed keys
        if keys[pygame.K_LEFT]:
            offsetX -= 1
        if keys[pygame.K_RIGHT]:
            offsetX += 1

        if keys[pygame.K_UP]:
            offsetY -= 1
        if keys[pygame.K_DOWN]:
            offsetY += 1

        # Clear the screen, and z-buffer
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);

        glViewport(0, 0, SCREEN_SIZE[0], SCREEN_SIZE[1])


        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        glOrtho(0.0, SCREEN_SIZE[0], 0.0,  SCREEN_SIZE[1], 0.0, 1.0)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        glTranslate(offsetX, offsetY,0)



        visualisationModel.draw(SCREEN_SIZE)

            # Show the screen
        pygame.display.flip()

if __name__ == "__main__":
    main()