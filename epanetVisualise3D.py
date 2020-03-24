from epanetvisualisation_base import epanetvisualisation_base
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
import epanet_project_reader as epr

def degreesToRadians(x):
    return x*(3.141592/180.0)

class EpanetVisualise3D (epanetvisualisation_base):
    def __init__(self,epamodel):
        super().__init__(epamodel)

        self.pipebuffer = visualisation.vertexbuffer.VertexBuffer_POS_COL()
        self.junctionbuffer = visualisation.vertexbuffer.VertexBuffer_POS_COL()
        self.gridbuffer = visualisation.vertexbuffer.VertexBuffer_POS_COL()

        self.offsetX = 30
        self.offsetY = 30
        self.offsetZ = -12

        self.fov = 60
        self.heading  = -86.5
        self.elevation = 45
        self.zoom = 100


        link_cols = {
            'CheckValvePipe': Colour(1.0, 1.0, 0.0),
            'Pump': Colour(1.0, 0.0, 1.0),
            'PRValve': Colour(1.0, 1.0, 1.0),
            'PSValve': Colour(1.0, 1.0, 1.0),
            'PBValve': Colour(1.0, 1.0, 1.0),
            'FCValve': Colour(1.0, 1.0, 1.0),
            'TCValve': Colour(1.0, 1.0, 1.0),
            'GPValve': Colour(1.0, 1.0, 1.0),
            'Pipe': Colour(1.0, 0.0, 0.0),
            'dummy': Colour(0.0, 0.0, 0.0)
        }

        ##put model into xz plane (i.e. floor)
        junction_lookup = {}
        random.seed(0)

        scale = 2000
        for link_type in epr.LINK_TYPES:
            label = epr.LINK_TYPES[link_type]
            if label in epamodel.model:
                for link_index in epamodel.model[label]:

                    data = epamodel.model[label][link_index]

                    ##col = Colour(random.random(), random.random(), random.random())
                    col = Colour(1,0,0)

                    c0 = epamodel.model['coordinates'][data['StartNodeIndex']]
                    x = c0['x']
                    y = c0['y']

                    try:
                        j0 = epamodel.model['Junction'][data['StartNodeIndex']]
                        z = j0['elevation']
                    except:
                        z = 0

                    v0 = glm.vec3(x, y, z)
                    v0 -= self.min +self.model_range/2
                    v0 /= self.model_range

                    v0 *= glm.normalize(self.model_range) * scale
                    ##v0 -= glm.vec3(scale/2,scale/2,0)

                    self.pipebuffer.set(glm.vec3(v0.x, 0, v0.y), col)

                    c1 = epamodel.model['coordinates'][data['EndNodeIndex']]
                    x = c1['x']
                    y = c1['y']

                    try:
                        j1 = epamodel.model['Junction'][data['EndNodeIndex']]
                        z = j1['elevation']
                    except:
                        z = 0

                    v1 = glm.vec3(x, y, z)
                    v1 -= self.min +self.model_range/2
                    v1 /= self.model_range

                    v1 *= glm.normalize(self.model_range) * scale

                    ##v1 -= glm.vec3(scale/2,scale/2,0)

                    self.pipebuffer.set(glm.vec3(v1.x, 0, v1.y), col)

                    alt_col = Colour(1,1,1)

                    if data['StartNodeIndex'] not in junction_lookup:
                        self.junctionbuffer.set(glm.vec3(v0.x, 0, v0.y), alt_col)
                        self.junctionbuffer.set(glm.vec3(v0.x, 5, v0.y), alt_col)

                        junction_lookup[data['StartNodeIndex']] = True

                    if data['EndNodeIndex'] not in junction_lookup:
                        self.junctionbuffer.set(glm.vec3(v1.x, 0, v1.y), alt_col)
                        self.junctionbuffer.set(glm.vec3(v1.x, 5, v1.y), alt_col)

                        junction_lookup[data['EndNodeIndex']] = True

        ##add a grid to see what things look like

        n = glm.normalize(self.model_range)

        self.min = glm.vec3(-scale/2,-scale/2,-scale/2)
        self.min.x *= n.x
        self.min.z *= n.y

        self.max = glm.vec3( scale/2, scale/2, scale/2)
        self.max.x *= n.x
        self.max.z *= n.y

        self.model_range.x = self.max.x - self.min.x
        self.model_range.y = self.max.y - self.min.y
        self.model_range.z = self.max.z - self.min.z

        stepX = self.model_range.x / 10.0
        stepZ = self.model_range.z / 10.0

        col = Colour(1, 1, 0)

        ##floorplan is in XZ with Y-up at zero
        for z in numpy.arange(self.min.z, self.max.z, stepZ):
            for x in numpy.arange(self.min.x, self.max.x, stepX):
                self.gridbuffer.set(glm.vec3(x, 0, z), col)
                self.gridbuffer.set(glm.vec3(x + stepX, 0, z), col)

                self.gridbuffer.set(glm.vec3(x, 0, z), col)
                self.gridbuffer.set(glm.vec3(x, 0, z + stepZ), col)

                self.gridbuffer.set(glm.vec3(x + stepX, 0, z), col)
                self.gridbuffer.set(glm.vec3(x + stepX, 0, z + stepZ), col)

                self.gridbuffer.set(glm.vec3(x, 0, z + stepZ), col)
                self.gridbuffer.set(glm.vec3(x, 0, z + stepZ), col)

        ##add the last line to close the grid
        self.gridbuffer.set(glm.vec3(self.min.x, 0, self.max.z), col)
        self.gridbuffer.set(glm.vec3(self.max.x, 0, self.max.z), col)

        self.gridbuffer.set(glm.vec3(0, 0, 0), col)
        self.gridbuffer.set(glm.vec3(0, 100, 0), col)

        self.pipebuffer.commit()
        self.junctionbuffer.commit()
        self.gridbuffer.commit()

    def update(self):

        zoom_factor = self.zoom / 100.0
        keys = pygame.key.get_pressed()  # checking pressed keys

        if keys[pygame.K_LSHIFT]:
            if keys[pygame.K_LEFT]:
                self.offsetX += (math.cos(degreesToRadians(self.heading+90)) * (1*zoom_factor))
                self.offsetZ += (math.sin(degreesToRadians(self.heading+90)) * (1*zoom_factor))

            if keys[pygame.K_RIGHT]:
                self.offsetX -= (math.cos(degreesToRadians(self.heading + 90)) * (1*zoom_factor))
                self.offsetZ -= (math.sin(degreesToRadians(self.heading + 90)) * (1*zoom_factor))

            if keys[pygame.K_UP]:
                self.offsetX -= (math.cos(degreesToRadians(self.heading)) * (1*zoom_factor))
                self.offsetZ -= (math.sin(degreesToRadians(self.heading)) * (1*zoom_factor))

            if keys[pygame.K_DOWN]:
                self.offsetX += (math.cos(degreesToRadians(self.heading)) * (1*zoom_factor))
                self.offsetZ += (math.sin(degreesToRadians(self.heading)) * (1*zoom_factor))

        else:
            if keys[pygame.K_LEFT]:
                self.heading -= (1)

            if keys[pygame.K_RIGHT]:
                self.heading += (1)

            if keys[pygame.K_UP]:
                self.elevation += (1)

            if keys[pygame.K_DOWN]:
                self.elevation -= (1)

        if keys[pygame.K_MINUS]:
            self.zoom += (1*zoom_factor)

        if keys[pygame.K_EQUALS]:
            self.zoom -= (1*zoom_factor)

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

        if self.elevation < 1:
            self.elevation = 1

        if self.zoom < 10:
            self.zoom = 10

        if self.zoom > 200:
            self.zoom = 200

    def draw(self, screen_res):

        origin = self.min + (self.model_range/2)

        origin.x = self.offsetX
        origin.y = 0
        origin.z = self.offsetZ

        mirror = glm.mat4(1)
        mirror[2][2] = -1
        model = glm.translate(glm.mat4(1.0),-origin) * mirror

        eye = glm.vec3()
        eye.x = origin.x + (math.cos(degreesToRadians(self.heading)) * (self.zoom * math.cos(degreesToRadians(self.elevation))))
        eye.z = origin.z + (math.sin(degreesToRadians(self.heading)) * (self.zoom * math.cos(degreesToRadians(self.elevation))))
        eye.y = (self.zoom * math.sin(degreesToRadians(self.elevation)))

        view = glm.lookAt(eye, origin, glm.vec3(0,1,0))

        proj = glm.perspectiveFovRH(degreesToRadians(self.fov),screen_res[0],screen_res[1],1, 1000.0)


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

        visualisation.TextRender.addText(600, 850, 8, 'model: '+ str(origin) +'\neye: ' + str(eye) + '\n'+str(self.fov) + ': heading ' + str(round(self.heading,2)) + ':elevation ' + str(round(self.elevation,2)) )

        visualisation.TextRender.addText(10, 850, 16, self.epamodel.to_string())
