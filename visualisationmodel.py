from epanetmodel import *
from OpenGL.GL import *
from OpenGL.GLU import *
from epanet_project_reader import NODE_TYPES, LINK_TYPES
from main import *
import glm
import numpy

import visualisation
from visualisation.colour import *

import random
angle = 0

class VisualisationModel:
    def __init__(self,epamodel):
        self.vertexbuffer = visualisation.vertexbuffer.VertexBuffer_POS_COL()

        self.primCount = 0

        screen_res = (1600,900)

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

        random.seed(0)
        for link_type in LINK_TYPES:
            label = LINK_TYPES[link_type]
            if label in epamodel.model:
                for link_index in epamodel.model[label]:

                    data = epamodel.model[label][link_index]

                    col = Colour(random.random(),random.random(),random.random())

                    c0 = epamodel.model['coordinates'][data['StartNodeIndex']]
                    x = c0['x']
                    y = c0['y']

                    try:
                        j0 = epamodel.model['Junction'][data['StartNodeIndex']]
                        z = j0['elevation']
                    except:
                        z = 0

                    self.vertexbuffer.set( glm.vec3(x,y,0),col)

                    c1 = epamodel.model['coordinates'][data['EndNodeIndex']]
                    x = c1['x']
                    y = c1['y']

                    try:
                        j1 = epamodel.model['Junction'][data['EndNodeIndex']]
                        z = j1['elevation']
                    except:
                        z = 0

                    self.vertexbuffer.set( glm.vec3(x,y,0),col)

                    self.primCount += 1

        ##add a grid to see what things look like

        stepX = self.model_range.x/10.0
        stepY = self.model_range.y/10.0

        col = Colour(1,1,0)

        for y in numpy.arange(self.min.y, self.max.y, stepY):
            for x in numpy.arange(self.min.x, self.max.x, stepX):
                self.vertexbuffer.set(glm.vec3(x,y,0), col)
                self.vertexbuffer.set(glm.vec3(x+stepX, y, 0), col)

                self.vertexbuffer.set(glm.vec3(x, y, 0), col)
                self.vertexbuffer.set(glm.vec3(x, y+stepY, 0), col)

                self.vertexbuffer.set(glm.vec3(x + stepX, y, 0), col)
                self.vertexbuffer.set(glm.vec3(x + stepX, y + stepY, 0), col)

                self.vertexbuffer.set(glm.vec3(x, y + stepY, 0), col)
                self.vertexbuffer.set(glm.vec3(x, y + stepY, 0), col)

        self.vertexbuffer.commit()

    def draw(self,screen_res):

        global angle
        ##angle += 0.0125

        ##put world space geometry into ortho space
        trans = glm.mat4(1.0)
        trans = glm.ortho(0,1600,0,900) * glm.scale(trans,glm.vec3(screen_res[0]/self.scale, screen_res[1]/self.scale,1)) * glm.translate(trans, glm.vec3(-self.min.x,-self.min.y,0))
        ##trans = glm.mat4(1.0)


        currentShader = visualisation.shader.shader_lookup['pos_col']
        uniTrans = currentShader.getUniform('projection')

        glUseProgram(currentShader.program)
        glUniformMatrix4fv(uniTrans, 1, GL_FALSE, glm.value_ptr(trans))
        glLineWidth(1.0)
        self.vertexbuffer.draw(currentShader)
        glDrawArrays(GL_LINES, 0, self.vertexbuffer.vertCount())

        glUseProgram(0)