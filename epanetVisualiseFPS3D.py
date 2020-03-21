from epanetVisualise3D import *
import visualisation
from visualisation.colour import Colour
import glm
import numpy
import random
import epanetmodel
import math

from OpenGL.GL import *

import pygame
from pygame.locals import *

def degreesToRadians(x):
    return x*(3.141592/180.0)

##  fps - eye is the position
##      - centre is target (eye + direction vectors)
##      - mouse x/y = direction vectors (y,x) z should be zero ;)
##      -

class EpanetVisualiseFPS3D (EpanetVisualise3D):
    def __init__(self,epamodel):
        super().__init__(epamodel)

        self.mouseIsPressed = False
        self.mousePos = glm.vec2()
        self.mouseOldPos = glm.vec2()
        self.mouseRelative = glm.vec2()
        self.position = glm.vec3(10,10,10)

    def update(self):

        zoom_factor = self.zoom / 100.0
        keys = pygame.key.get_pressed()  # checking pressed keys

        self.mouseOldPos = self.mousePos
        self.mousePos = glm.vec2(pygame.mouse.get_pos()[0],pygame.mouse.get_pos()[1])

        self.mouseRelative = self.mousePos - self.mouseOldPos

        if pygame.mouse.get_pressed()[0] == 1:
            ##update heading
            self.heading += self.mouseRelative.x/2.0
            self.elevation+= self.mouseRelative.y/2.0

            if self.mouseIsPressed == False:
                self.mouseIsPressed = True
                ##self.mousePos = pygame.mouse.get_pos()

            ##pygame.mouse.set_pos(self.mousePos[0], self.mousePos[1])

        else:
            if self.mouseIsPressed == True:
                self.mouseIsPressed = False
                ##pygame.mouse.set_pos(self.mousePos[0], self.mousePos[1])

        if keys[pygame.K_LEFT]:
            self.position.x -= (math.cos(degreesToRadians(self.heading+90)) * (1*zoom_factor))
            self.position.z -= (math.sin(degreesToRadians(self.heading+90)) * (1*zoom_factor))

        if keys[pygame.K_RIGHT]:
            self.position.x += (math.cos(degreesToRadians(self.heading + 90)) * (1*zoom_factor))
            self.position.z += (math.sin(degreesToRadians(self.heading + 90)) * (1*zoom_factor))

        if keys[pygame.K_UP]:
            self.position.x += (math.cos(degreesToRadians(self.heading)) * (1*zoom_factor))
            self.position.y -= math.sin(degreesToRadians(self.elevation))* (1*zoom_factor)
            self.position.z += (math.sin(degreesToRadians(self.heading)) * (1*zoom_factor))

        if keys[pygame.K_DOWN]:
            self.position.x -= (math.cos(degreesToRadians(self.heading)) * (1*zoom_factor))
            self.position.y += math.sin(degreesToRadians(self.elevation)) * (1 * zoom_factor)
            self.position.z -= (math.sin(degreesToRadians(self.heading)) * (1*zoom_factor))

        if self.fov < 0.01:
            self.fov = 0.01

        if self.fov > 179.0:
            self.fov = 179.0

        if self.heading < 0:
            self.heading += 360

        if self.heading > 360:
            self.heading -= 360

        if self.elevation > 89:
            self.elevation = 89

        if self.elevation < -89:
            self.elevation = -89

        if self.zoom < 10:
            self.zoom = 10

        if self.zoom > 200:
            self.zoom = 200

    def draw(self, screen_res):

        origin = glm.vec3(0,0,0)

        origin.x = self.position.x + (math.cos(degreesToRadians(self.heading))) ##* (self.zoom * math.cos(degreesToRadians(self.elevation))))
        origin.y = self.position.y - 1 * math.sin(degreesToRadians(self.elevation))
        origin.z = self.position.z + (math.sin(degreesToRadians(self.heading))) ##* (self.zoom * math.cos(degreesToRadians(self.elevation))))

        mirror = glm.mat4(1)
        mirror[2][2] = -1
        model = glm.translate(glm.mat4(1.0), -origin) * mirror

        view = glm.lookAt(self.position, origin, glm.vec3(0,1,0))

        proj = glm.perspectiveFov(degreesToRadians(self.fov),screen_res[0],screen_res[1],1.0, 32000.0)


        currentShader = visualisation.shader.shader_lookup['pos_col']
        uniTrans = currentShader.getUniform('projection')

        glUseProgram(currentShader.program)

        transform = proj * view * model

        glUniformMatrix4fv(uniTrans, 1, GL_FALSE, glm.value_ptr(transform))
        glLineWidth(5)
        self.pipebuffer.draw(currentShader)
        glDrawArrays(GL_LINES, 0, self.pipebuffer.vertCount())

        glLineWidth(1)
        self.junctionbuffer.draw(currentShader)
        glDrawArrays(GL_LINES, 0, self.junctionbuffer.vertCount())

        self.gridbuffer.draw(currentShader)
        glDrawArrays(GL_LINES, 0, self.gridbuffer.vertCount())

        glUseProgram(0)

        debugText = ''
        debugText += 'model: ' + str(origin)
        debugText += '\neye: ' + str(self.position) + '\n'
        debugText += str(self.fov) + ': heading '
        debugText += str(round(self.heading, 2))
        debugText += ':elevation ' + str(round(self.elevation, 2)) + '\n'
        debugText += 'mouse rel:' + str(self.mouseRelative) + ' buttons: ' + str(pygame.mouse.get_pressed())

        visualisation.TextRender.addText(600, 850, 8,  debugText)

        visualisation.TextRender.addText(10, 850, 16, self.epamodel.ToString())
