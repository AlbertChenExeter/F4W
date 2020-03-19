from epanetmodel import *

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GL import shaders

from shader import *
from vertexbuffer import *

import numpy as np
import glm

from main import *

import textrenderer as TR
angle = 0

class Vector3:
    def __init__(self, x, y,z):
        self.x = x
        self.y = y
        self.z = z

class VisualisationModel:
    def __init__(self,epamodel):
        self.max = Vector3(float('-inf'), float('-inf'), float('-inf'))
        self.min = Vector3(float('inf'), float('inf'), float('inf'))

        type = node_types[0]
        for node_index in epamodel.model[type]:
            coord = epamodel.model['coordinates'][node_index]
            junction = epamodel.model[type][node_index]

            if coord['x'] > self.max.x:
                self.max.x = coord['x']

            if coord['x'] < self.min.x:
                self.min.x = coord['x']

            if coord['y'] > self.max.y:
                self.max.y = coord['y']

            if coord['y'] < self.min.y:
                self.min.y = coord['y']

            if junction['elevation'] > self.max.z:
                self.max.z = junction['elevation']

            if junction['elevation'] < self.min.z:
                self.min.z = junction['elevation']

        self.model_range = Vector3(0, 0, 0)

        self.model_range.x = self.max.x - self.min.x
        self.model_range.y = self.max.y - self.min.y
        self.model_range.z = self.max.z - self.min.z

        self.scale = self.model_range.x

        if self.model_range.y > self.scale:
            self.scale = self.model_range.y

        self.scale = self.scale / 1.0

        self.vertexbuffer = VertexBuffer_POS_COL()

        self.primCount = 0

        screen_res = (1600,900)

        link_cols = {
            'CheckValvePipe': TR.Colour(1.0, 1.0, 0.0),
            'Pump': TR.Colour(1.0, 0.0, 1.0),
            'PRValve': TR.Colour(1.0, 1.0, 1.0),
            'PSValve': TR.Colour(1.0, 1.0, 1.0),
            'PBValve': TR.Colour(1.0, 1.0, 1.0),
            'FCValve': TR.Colour(1.0, 1.0, 1.0),
            'TCValve': TR.Colour(1.0, 1.0, 1.0),
            'GPValve': TR.Colour(1.0, 1.0, 1.0),
            'Pipe': TR.Colour(1.0, 0.0, 0.0),
            'dummy': TR.Colour(0.0, 0.0, 0.0)
        }

        for link_type in link_types:
            label = link_types[link_type]
            if label in epamodel.model:
                for link_index in epamodel.model[label]:

                    data = epamodel.model[label][link_index]

                    c0 = epamodel.model['coordinates'][data['start']]
                    c1 = epamodel.model['coordinates'][data['end']]

                    x = ((c0['x'] - self.min.x) / self.scale) * screen_res[0]
                    y = ((c0['y'] - self.min.y) / self.scale) * screen_res[1]

                    self.vertexbuffer.SetPosition(x,y,0)
                    self.vertexbuffer.SetColour(link_cols[label])

                    x = ((c1['x'] - self.min.x) / self.scale) * screen_res[0]
                    y = ((c1['y'] - self.min.y) / self.scale) * screen_res[1]

                    self.vertexbuffer.SetPosition(x, y, 0)
                    self.vertexbuffer.SetColour(link_cols[label])

                    self.primCount += 1

        self.vertexbuffer.commit()

    def draw(self,screen_res):


        global angle
        angle += 0.025

        trans = glm.mat4(1.0)
        trans = glm.ortho(0,1600,0,900) *glm.translate(trans, glm.vec3(800,450,0))* glm.rotate(trans,angle, glm.vec3(0,0,1))* glm.translate(trans, glm.vec3(-800,-450,0))
        ##trans = glm.mat4(1.0)

        global shader_lookup
        currentShader = shader_lookup['pos_col']
        uniTrans = currentShader.getUniform('projection')

        glUseProgram(currentShader.program)
        glUniformMatrix4fv(uniTrans, 1, GL_FALSE, glm.value_ptr(trans))
        glLineWidth(2.0)
        self.vertexbuffer.draw(currentShader)
        glDrawArrays(GL_LINES, 0, self.primCount*2)

        glUseProgram(0)