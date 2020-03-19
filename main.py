import os
import epanet.toolkit as en
from epanetmodel import *
from visualisationmodel import *

SCREEN_SIZE = (1600, 900)

from OpenGL.GLUT import *
from OpenGL.GL import *
from OpenGL.GL import shaders
import numpy as np

import glm
import time

import pygame
from pygame.locals import *

from timer import *

rTime = Timer();

shaderProgram = None


def init():
    pass

current_model = None

def drawText(x, y,size, text):
    font = pygame.font.Font(None, size)

    temp_str = ''

    for ch in text:
        if ch == '\n':
            ##do stuff
            position = (x, y, 0)
            textSurface = font.render(temp_str, True, (255, 255, 255, 255), (0, 0, 0, 0))
            textData = pygame.image.tostring(textSurface, "RGBA", True)
            glRasterPos3d(*position)
            glDrawPixels(textSurface.get_width(), textSurface.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, textData)
            y -= size
            temp_str = ''
        else:
            temp_str += ch

    if len(temp_str) > 0:
        position = (x, y, 0)
        textSurface = font.render(temp_str, True, (255, 255, 255, 255), (0, 0, 0, 0))
        textData = pygame.image.tostring(textSurface, "RGBA", True)
        glRasterPos3d(*position)
        glDrawPixels(textSurface.get_width(), textSurface.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, textData)


def main():
    pygame.init()
    screen = pygame.display.set_mode(SCREEN_SIZE, HWSURFACE | OPENGL | DOUBLEBUF)

    init()

    ##load model
    current_model = EPAnetModel('inputs/WIS309_names_shortened.inp')
    ##current_model = EPAnetModel('inputs/d-town.inp')
    ##current_model = EPAnetModel('inputs/net1.inp')

    ##no! current_model.simulate()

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

        if False:
            glMatrixMode(GL_PROJECTION)
            glLoadIdentity()
            glOrtho(0.0, SCREEN_SIZE[0], 0.0,  SCREEN_SIZE[1], 0.0, 1.0)
            glMatrixMode(GL_MODELVIEW)
            glLoadIdentity()
            glTranslate(offsetX, offsetY,0)

        visualisationModel.draw(SCREEN_SIZE)

        drawText(10,850,30, current_model.ToString() )

        rTime.addFrame()

        drawText(1500, 850, 30, str(round(rTime.get()*1000.0,2)))

            # Show the screen
        pygame.display.flip()

if __name__ == "__main__":
    main()