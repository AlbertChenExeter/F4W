from epanetmodel import *

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GL import shaders

import numpy as np
import glm

import main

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

        position = []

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
                    position.append(x)
                    position.append(y)
                    position.append(0)

                    x = ((c1['x'] - self.min.x) / self.scale) * screen_res[0]
                    y = ((c1['y'] - self.min.y) / self.scale) * screen_res[1]

                    ##position.append((x/800.0) - 1.0)
                    ##position.append((y/450) - 1.0)
                    position.append(x)
                    position.append(y)
                    position.append(0)

                    self.primCount += 1


        position = np.array(position, dtype=np.float32)

        VBO = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, VBO)
        glBufferData(GL_ARRAY_BUFFER, position.nbytes, position, GL_STATIC_DRAW)

        VERTEX_SHADER = """

            #version 330

            in vec4 position;

            uniform mat4 projection;

            void main() 
            {
                gl_Position = projection * position;
            }


            """

        FRAGMENT_SHADER = """
            #version 330

                void main() {

                gl_FragColor = 

                vec4(1.0f, 0.0f,0.0f,1.0f);

                }

            """


        vertexshader = shaders.compileShader(VERTEX_SHADER, GL_VERTEX_SHADER)
        fragmentshader = shaders.compileShader(FRAGMENT_SHADER, GL_FRAGMENT_SHADER)

        self.shaderProgram = shaders.compileProgram(vertexshader, fragmentshader)

        position = glGetAttribLocation(self.shaderProgram, 'position')
        glVertexAttribPointer(position, 3, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(position)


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

        if True:

            global angle
            angle += 1

            trans = glm.ortho(0,1600,0,900)
            ##trans = glm.mat4(1.0)

            uniTrans = glGetUniformLocation(self.shaderProgram, 'projection')

            glUseProgram(self.shaderProgram)
            glUniformMatrix4fv(uniTrans, 1, GL_FALSE, glm.value_ptr(trans))
            glLineWidth(2.0)
            glDrawArrays(GL_LINES, 0, self.primCount*2)

            glUseProgram(0)
        else:
            glLineWidth(2.0)
            glBegin(GL_LINES)

            for key in link_cols:
            ##for key in self.drawmodel:
                col = link_cols[key]
                glColor3f(col[0], col[1], col[2])

                if key in self.drawmodel:
                    for vert in self.drawmodel[key]:
                        x = ((vert[0] - self.min.x) / self.scale) * screen_res[0]
                        y = ((vert[1] - self.min.y) / self.scale) * screen_res[1]
                        glVertex3f(x, y, 0)

            glEnd()

            glDrawArrays(GL_TRIANGLES, 0, 0);