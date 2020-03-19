from epanetmodel import *

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GL import shaders

from shader import *
from vertexbuffer import *

import numpy as np
import glm

from main import *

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

        for link_type in link_types:
            label = link_types[link_type]
            if label in epamodel.model:
                for link_index in epamodel.model[label]:

                    data = epamodel.model[label][link_index]

                    c0 = epamodel.model['coordinates'][data['start']]
                    c1 = epamodel.model['coordinates'][data['end']]

                    x = ((c0['x'] - self.min.x) / self.scale) * screen_res[0]
                    y = ((c0['y'] - self.min.y) / self.scale) * screen_res[1]

                    ##position.append((x/800.0) - 1.0)
                    ##position.append((y/450) - 1.0)
                    self.vertexbuffer.position.append(x)
                    self.vertexbuffer.position.append(y)
                    self.vertexbuffer.position.append(0)

                    self.vertexbuffer.colour.append(1.0)
                    self.vertexbuffer.colour.append(1.0)
                    self.vertexbuffer.colour.append(1.0)
                    self.vertexbuffer.colour.append(1.0)

                    x = ((c1['x'] - self.min.x) / self.scale) * screen_res[0]
                    y = ((c1['y'] - self.min.y) / self.scale) * screen_res[1]

                    ##position.append((x/800.0) - 1.0)
                    ##position.append((y/450) - 1.0)
                    self.vertexbuffer.position.append(x)
                    self.vertexbuffer.position.append(y)
                    self.vertexbuffer.position.append(0)

                    self.vertexbuffer.colour.append(1.0)
                    self.vertexbuffer.colour.append(1.0)
                    self.vertexbuffer.colour.append(1.0)
                    self.vertexbuffer.colour.append(1.0)

                    self.primCount += 1

        self.vertexbuffer.position.append(0)
        self.vertexbuffer.position.append(0)
        self.vertexbuffer.position.append(0)

        self.vertexbuffer.colour.append(1.0)
        self.vertexbuffer.colour.append(1.0)
        self.vertexbuffer.colour.append(1.0)
        self.vertexbuffer.colour.append(1.0)

        self.vertexbuffer.position.append(1600)
        self.vertexbuffer.position.append(900)
        self.vertexbuffer.position.append(0)

        self.vertexbuffer.colour.append(1.0)
        self.vertexbuffer.colour.append(0.0)
        self.vertexbuffer.colour.append(0.0)
        self.vertexbuffer.colour.append(1.0)

        self.primCount += 1

        self.vertexbuffer.commit()

        self.textBuffer = VertexBuffer_POS_UV_COL()

        self.textBuffer.SetPosition(0, 900 - 0, 0)
        self.textBuffer.SetColour(1, 1, 1, 1)
        self.textBuffer.SetUV0(0, 1 - 0)

        self.textBuffer.SetPosition(500, 900 - 0, 0)
        self.textBuffer.SetColour(1, 1, 1, 1)
        self.textBuffer.SetUV0(1, 1 - 0)

        self.textBuffer.SetPosition(500, 900 - 500, 0)
        self.textBuffer.SetColour(1, 1, 1, 1)
        self.textBuffer.SetUV0(1, 1 - 1)

        self.textBuffer.SetPosition(0, 900 - 0, 0)
        self.textBuffer.SetColour(1, 1, 1, 1)
        self.textBuffer.SetUV0(0, 1 - 0)

        self.textBuffer.SetPosition(500, 900 - 500, 0)
        self.textBuffer.SetColour(1, 1, 1, 1)
        self.textBuffer.SetUV0(1, 1 - 1)

        self.textBuffer.SetPosition(0, 900 - 500, 0)
        self.textBuffer.SetColour(1, 1, 1, 1)
        self.textBuffer.SetUV0(0, 1 - 1)

        self.textBuffer.commit()


    def draw(self,screen_res):
        link_cols = {
            'CheckValvePipe': (1.0, 1.0, 0.0),

            'Pump': (1.0, 0.0, 1.0),
            'PRValve': (1.0, 1.0, 1.0),
            'PSValve': (1.0, 1.0, 1.0),
            'PBValve': (1.0, 1.0, 1.0),
            'FCValve': (1.0, 1.0, 1.0),
            'TCValve': (1.0, 1.0, 1.0),
            'GPValve': (1.0, 1.0, 1.0),
            'Pipe': (1.0, 0.0, 0.0),
            'dummy': (0.0, 0.0, 0.0)
        }

        global angle
        angle += 0.05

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

        currentShader = shader_lookup['pos_uv_col']
        uniTrans = currentShader.getUniform('projection')

        glUseProgram(currentShader.program)
        glUniformMatrix4fv(uniTrans, 1, GL_FALSE, glm.value_ptr(trans))
        glLineWidth(2.0)
        self.textBuffer.draw(currentShader)

        glBindTexture(GL_TEXTURE_2D, 1)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
        ##glDrawArrays(GL_TRIANGLES, 0, self.textBuffer.vertCount())
