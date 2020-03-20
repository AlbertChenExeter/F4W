import visualisation
import visualisation.colour as COL
import pygame
from pygame.locals import *

from visualisationmodel import *
from epanetmodel import *


from OpenGL.GLUT import *
from OpenGL.GL import *
from OpenGL.GL import shaders
import numpy as np


SCREEN_SIZE = (1600, 900)

import glm

from timer import *

rTime = Timer();

current_model = None

def main():
    count = 0
    pygame.init()
    screen = pygame.display.set_mode(SCREEN_SIZE, HWSURFACE | OPENGL | DOUBLEBUF)

    visualisation.startUp()

    ##load model
    current_model = EPAnetModel('inputs/WIS309_names_shortened.inp')
    ##current_model = EPAnetModel('inputs/d-town.inp')
    ##current_model = EPAnetModel('inputs/net1.inp')

    ##no! current_model.simulate()

    visualisationModel = VisualisationModel(current_model)


    offsetX = 0
    offsetY = 0

    visualisation.TextRender.onFrameStart()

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
        glClearColor(0,0,0,1)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
        glViewport(0, 0, SCREEN_SIZE[0], SCREEN_SIZE[1])


        visualisationModel.draw(SCREEN_SIZE)
        visualisation.TextRender.onFrameStart()

        visualisation.TextRender.addText(10,850,16, current_model.ToString() )

        rTime.addFrame()

        visualisation.TextRender.addText(1600, 850, 16, str(round(rTime.get()*1000.0,2)),'right')

        visualisation.TextRender.onFrameEnd()


        pygame.display.flip()

if __name__ == "__main__":
    main()