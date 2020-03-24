from epanetvisualisation_base import epanetvisualisation_base
import visualisation
from visualisation.colour import Colour
import glm
import numpy
import random
import epanetmodel
import epanet_project_reader as epr

from OpenGL.GL import *
import numpy as np

import pygame
from pygame.locals import *

class EpanetViewSim2D (epanetvisualisation_base):
    def __init__(self,epamodel):
        super().__init__(epamodel)

        self.linkbuffer = visualisation.vertexbuffer.VertexBuffer_POS_COL()
        self.nodebuffer = None

        self.updateTick = 0
        self.currentSimulationFrame = 0
        self.currentSimulationLabel = ''
        self.ticksPerUpdate = 10
        self.simulationLabel = 'pressure'

        ##build max/min for stuff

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

                    self.linkbuffer.set(glm.vec3(x, y, 0), col)

                    c1 = epamodel.model['coordinates'][data['EndNodeIndex']]
                    x = c1['x']
                    y = c1['y']

                    try:
                        j1 = epamodel.model['Junction'][data['EndNodeIndex']]
                        z = j1['elevation']
                    except:
                        z = 0

                    self.linkbuffer.set(glm.vec3(x, y, 0), col)

        ##add a grid to see what things look like

        stepX = self.model_range.x / 10.0
        stepY = self.model_range.y / 10.0

        col = Colour(1, 1, 0)

        if False:
            for y in numpy.arange(self.min.y, self.max.y, stepY):
                for x in numpy.arange(self.min.x, self.max.x, stepX):
                    self.linkbuffer.set(glm.vec3(x, y, 0), col)
                    self.linkbuffer.set(glm.vec3(x + stepX, y, 0), col)

                    self.linkbuffer.set(glm.vec3(x, y, 0), col)
                    self.linkbuffer.set(glm.vec3(x, y + stepY, 0), col)

                    self.linkbuffer.set(glm.vec3(x + stepX, y, 0), col)
                    self.linkbuffer.set(glm.vec3(x + stepX, y + stepY, 0), col)

                    self.linkbuffer.set(glm.vec3(x, y + stepY, 0), col)
                    self.linkbuffer.set(glm.vec3(x, y + stepY, 0), col)

        self.linkbuffer.commit()

        self.buildNodeBuffer(0)

    def buildNodeBuffer(self, index):

        frame = None

        return

        if self.simulationLabel == 'quality':
            self.currentSimulationLabel = list(self.epamodel.quality_node_dictionary.keys())[index]
            frame = self.epamodel.quality_node_dictionary[self.currentSimulationLabel]


        else:
            self.currentSimulationLabel = list(self.epamodel.hydraulic_node_dictionary.keys())[index]
            frame = self.epamodel.hydraulic_node_dictionary[self.currentSimulationLabel]

        if self.nodebuffer is None:
            ##create all the geometry required
            self.nodebuffer = visualisation.vertexbuffer.VertexBuffer_POS_COL()

            col = Colour(1,1,1,1)

            for key in frame:
                pos = self.epamodel.model['coordinates_lookup'][key]

                val = self.epamodel.simulationRange[self.simulationLabel].get(frame[key][self.simulationLabel])
                val /= 2.0
                val += 0.5

                col = Colour(val, val, val, 1)

                centre = glm.vec3(pos['x'],pos['y'],0)
                size = 20

                self.nodebuffer.SetPosition(centre.x - size, centre.y - size, 0)
                self.nodebuffer.SetPosition(centre.x + size, centre.y - size, 0)
                self.nodebuffer.SetPosition(centre.x - size, centre.y + size, 0)

                self.nodebuffer.SetPosition(centre.x + size, centre.y - size, 0)
                self.nodebuffer.SetPosition(centre.x + size, centre.y + size, 0)
                self.nodebuffer.SetPosition(centre.x - size, centre.y + size, 0)

                self.nodebuffer.SetColour(col)
                self.nodebuffer.SetColour(col)
                self.nodebuffer.SetColour(col)

                self.nodebuffer.SetColour(col)
                self.nodebuffer.SetColour(col)
                self.nodebuffer.SetColour(col)

            # push colours into nodebuffer
            self.nodebuffer.commit()
        else:
            self.nodebuffer.colour = []

            for key in frame:
                val = self.epamodel.simulationRange[self.simulationLabel].get(frame[key][self.simulationLabel])

                col = Colour(val, val, val, 1)

                self.nodebuffer.SetColour(col)
                self.nodebuffer.SetColour(col)
                self.nodebuffer.SetColour(col)

                self.nodebuffer.SetColour(col)
                self.nodebuffer.SetColour(col)
                self.nodebuffer.SetColour(col)

            ##commit colour stream
            data = np.array(self.nodebuffer.colour, dtype=np.float32)

            glBindBuffer(GL_ARRAY_BUFFER, self.nodebuffer.VBO[1])
            glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)

    def update(self):

        offsetX = 0##make these self.stuff
        offsetY = 0

        keys = pygame.key.get_pressed()  # checking pressed keys

        if keys[pygame.K_LEFT]:
            offsetX -= 1

        if keys[pygame.K_RIGHT]:
            offsetX += 1

        if keys[pygame.K_UP]:
            offsetY -= 1

        if keys[pygame.K_DOWN]:
            offsetY += 1

        return
        key_count = 0
        if self.simulationLabel == 'quality':
            key_count = len(self.epamodel.quality_node_dictionary.keys())
        else:
            key_count = len(self.epamodel.hydraulic_node_dictionary.keys())

        self.currentSimulationFrame = int(self.updateTick / self.ticksPerUpdate) % key_count
        self.buildNodeBuffer(self.currentSimulationFrame)

        self.updateTick += 1

    def draw(self, screen_res):

        scale = glm.mat4(1)
        scale = glm.scale(scale,glm.vec3(800/self.scale, 800/self.scale,1))
        trans = glm.mat4(1.0)
        trans = glm.ortho(0,screen_res[0],0,screen_res[1]) * scale * glm.translate(trans, glm.vec3(-self.min.x + (self.model_range.x/2),-self.min.y + (self.model_range.y/4),0))


        currentShader = visualisation.shader.shader_lookup['pos_col']
        uniTrans = currentShader.getUniform('projection')

        glUseProgram(currentShader.program)
        glUniformMatrix4fv(uniTrans, 1, GL_FALSE, glm.value_ptr(trans))
        glLineWidth(1.0)
        self.linkbuffer.draw(currentShader)
        glDrawArrays(GL_LINES, 0, self.linkbuffer.vertCount())

        return
        self.nodebuffer.draw(currentShader)
        glDrawArrays(GL_TRIANGLES, 0, self.nodebuffer.vertCount())

        glUseProgram(0)

        visualisation.TextRender.addText(10, 850, 16, self.epamodel.ToString())

        visualisation.TextRender.addText(1000, 850, 16, 'Sim: '+self.simulationLabel + ' Time: ' + str(self.currentSimulationLabel ) )