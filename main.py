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

from shader import *
from texture import *
import textrenderer as TR

shaderProgram = None



def visualisationInit():
    Shader_Init()
    TR.textRenderer = TR.TextRenderer();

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
    count = 0
    pygame.init()
    screen = pygame.display.set_mode(SCREEN_SIZE, HWSURFACE | OPENGL | DOUBLEBUF)

    visualisationInit()

    ##load model
    current_model = EPAnetModel('inputs/WIS309_names_shortened.inp')
    ##current_model = EPAnetModel('inputs/d-town.inp')
    ##current_model = EPAnetModel('inputs/net1.inp')

    ##no! current_model.simulate()

    visualisationModel = VisualisationModel(current_model)


    offsetX = 0
    offsetY = 0

    TR.textRenderer.onFrameStart()

    TR.textRenderer.textBuffer.set(glm.vec3(0, 450, 0), glm.vec2(0, 0), TR.Colour(1, 0, 0, 1))
    TR.textRenderer.textBuffer.set(glm.vec3(100, 450, 0), glm.vec2(1, 0), TR.Colour(0, 1, 0, 1))
    TR.textRenderer.textBuffer.set(glm.vec3(100, 550, 0), glm.vec2(1, 1), TR.Colour(0, 0, 1, 1))

    ##textrenderer.textRenderer.addText(800, 450, 40, "testing TESTING 123")
    TR.textRenderer.textBuffer.commit()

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
        TR.textRenderer.onFrameStart()

        TR.textRenderer.addText(100,850,30, current_model.ToString() )

        TR.textRenderer.addText(700, 450, 30, "@CHeck\n1234567890")

        TR.textRenderer.addText(800, count, 10, str(count) )
        count+=10


        rTime.addFrame()

        TR.textRenderer.addText(1000, 850, 30, str(round(rTime.get()*1000.0,2)))

        TR.textRenderer.onFrameEnd()
            # Show the screen
        pygame.display.flip()

if __name__ == "__main__":
    main()