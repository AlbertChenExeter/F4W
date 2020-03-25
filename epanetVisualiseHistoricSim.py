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

from debugmenu import *

colour_range = [Colour(0,0,1),Colour(0,1,1),Colour(0,1,0),Colour(1,1,0), Colour(1,0,0)]

class ColourTable:
    def __init__(self,numeric_range, colour_range):
        self.numeric_range = numeric_range
        self.colour_range = colour_range

    def colour(self, value):
        pval = self.numeric_range.get(value)

        if pval == 1.0:
            pval = 0.99

        try:
            return self.colour_range[int(pval*len(self.colour_range))]
        except:
            return Colour(0,0,0)

class ValueHolder:
    def __init__(self,data, colourtable):
        self.data = data
        self.colourtable = colourtable
        self.ticks_per_step = 10
        self.frame = 0
        self.ticks = 0
        self.update_visualisation = False
        self.key = 0

    def update(self, ticks):
        self.ticks += ticks

        if self.ticks_per_step > 0 :
            while self.ticks >= self.ticks_per_step:
                self.update_visualisation = True
                self.ticks -= self.ticks_per_step
                self.frame += 1
        else:
            self.frame += 1

        if self.frame >= len(self.data):
            self.frame = 0

    def getcolour(self, label):
        try:
            self.key = list(self.data)[self.frame]
            val = self.data[self.key][label]['pressure']

            if val < 25:
                return Colour(0,0,1)

            if val < 50:
                return Colour(0,1,1)

            if val < 75:
                return Colour(0,1,0)

            if val < 100:
                return Colour(1,1,0)

            return Colour(1,0,0)

            return self.colourtable.colour(val)

        except:
            return Colour(0, 0, 0)

    def __str__(self):

        day = self.key % (60 * 24)
        hour = self.key % (24)
        min = self.key % (60)
        return 'Day ' + str (day+1) +', ' + str(hour)+':'+str(min)

class DebugMenu_Test (DebugMenuOption):
    def __init__(self,name, parent):
        super().__init__(name, parent)

        ##don;t add to this!!!!
        self.add(DebugMenuOption_Float('scale',self,{'min' : 0,'max' : 1600,'step' : 1,'val' : 980}))
        self.add(DebugMenuOption_Float('trans x', self, {'min': -1000, 'max': 1000, 'step': 1, 'val': -438}))
        self.add(DebugMenuOption_Float('trans Y', self, {'min': -1000, 'max': 1000, 'step': 1, 'val': -1757, 'held' : False}))

DebugMenu.add( DebugMenu_Test('Test', DebugMenu))


class DebugMenuHistoricVis (DebugMenuOption):
    def __init__(self,name, parent):
        super().__init__(name, parent)

        self.add(DebugMenuOption_Float('scale', self, {'min': 0, 'max': 3200, 'step': 1, 'val': 980}))
        self.add(DebugMenuOption_Float('trans x', self, {'min': -4000, 'max': 4000, 'step': 1, 'val': -438}))
        self.add(DebugMenuOption_Float('trans y', self, {'min': -4000, 'max': 4000, 'step': 1, 'val': -1757}))
        self.add(DebugMenuOption_Int('sim_speed', self, {'min': 1, 'max': 120, 'step': 1, 'val': 30, 'held_input' : False}))

DebugMenu.add( DebugMenuHistoricVis('Historic Simulation', DebugMenu))



class EpanetVisualiseHistoricSim (epanetvisualisation_base):
    def __init__(self,epamodel):
        super().__init__(epamodel)

        self.linkbuffer = None
        self.nodebuffer = None

        self.updateTick = 0
        self.currentSimulationFrame = 0
        self.currentSimulationLabel = ''
        self.ticksPerUpdate = 10
        self.simulationLabel = 'pressure'

        self.nodeModes = ['normal', 'node_quality','junction_pressure','junction_demand_deficit']
        self.linkModes = ['normal', 'link_flow', 'link_velocity','valve_status','pump_state']

        self.current_nodeMode = 0
        self.current_linkMode = 0

        self.valueHolder = ValueHolder(self.epamodel.inp_proj_result.HydraulicNodes, ColourTable(self.epamodel.inp_proj_result.Ranges['junction_pressure'], colour_range))

        self.buildNodeBuffer(self.valueHolder)
        self.buildLinkBuffer(0)

        ##force to do node pressure
        ##use debug menu to scrub time

    def buildLinkBuffer(self, index):

        if self.linkbuffer is None:
            self.linkbuffer = visualisation.vertexbuffer.VertexBuffer_POS_COL()

            for link_type in epr.LINK_TYPES:
                label = epr.LINK_TYPES[link_type]
                if label in self.epamodel.model:
                    for link_index in self.epamodel.model[label]:
                        data = self.epamodel.model[label][link_index]

                        col = Colour(0, 0, 0)

                        c0 = self.epamodel.model['coordinates'][data['StartNodeIndex']]
                        x = c0['x']
                        y = c0['y']

                        try:
                            j0 = self.epamodel.model['Junction'][data['StartNodeIndex']]
                            z = j0['elevation']
                        except:
                            z = 0

                        self.linkbuffer.set(glm.vec3(x, y, 0), col)

                        c1 = self.epamodel.model['coordinates'][data['EndNodeIndex']]
                        x = c1['x']
                        y = c1['y']

                        try:
                            j1 = self.epamodel.model['Junction'][data['EndNodeIndex']]
                            z = j1['elevation']
                        except:
                            z = 0

                        self.linkbuffer.set(glm.vec3(x, y, 0), col)

            self.linkbuffer.commit()
        else:
            ##reset colour data
            pass

    def buildNodeBuffer(self, valueHolder):
        if self.nodebuffer is None:
            ##create all the geometry required
            self.nodebuffer = visualisation.vertexbuffer.VertexBuffer_POS_COL()

            col = Colour(1,1,1,1)

            for node_type in epr.NODE_TYPES:
                label = epr.NODE_TYPES[node_type]
                if label in self.epamodel.model:
                    for link_index in self.epamodel.model[label]:
                        data = self.epamodel.model[label][link_index]

                        val = 1.0
                        col = Colour(val, val, val, 1)

                        centre = glm.vec3(data['Position'][0], data['Position'][1], 0)
                        size = 20

                        if label == epr.NODE_TYPES[0]:
                            size = 20
                        else:
                            size = 40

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
            if valueHolder.update_visualisation == True:
                valueHolder.update_visualisation = False
                self.nodebuffer.colour = []

                for node_type in epr.NODE_TYPES:
                    label = epr.NODE_TYPES[node_type]
                    if label in self.epamodel.model:
                        for link_index in self.epamodel.model[label]:
                            data = self.epamodel.model[label][link_index]

                            col = valueHolder.getcolour(data['Name'])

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

        ##work out what the simualtion visualisation
        ##fill everything up with data when it needs it

        self.valueHolder.update(1)
        self.valueHolder.ticks_per_step = DebugMenu.getChild('Historic Simulation').getChild('sim_speed').getAttrib('value')


    def draw(self, screen_res):

        self.buildNodeBuffer(self.valueHolder)

        scale = glm.mat4(1)

        scale_mag = DebugMenu.getChild('Historic Simulation').getChild('scale').getAttrib('value')

        transX = DebugMenu.getChild('Historic Simulation').getChild('trans x').getAttrib('value')
        transY = DebugMenu.getChild('Historic Simulation').getChild('trans y').getAttrib('value')

        scale = glm.scale(scale,glm.vec3(scale_mag/self.scale, scale_mag/self.scale,1))
        trans = glm.mat4(1.0)
        trans = glm.ortho(0,screen_res[0],0,screen_res[1]) * scale * glm.translate(trans, glm.vec3(-self.min.x + (self.model_range.x/2)+transX,-self.min.y + (self.model_range.y/2)+transY,0))


        currentShader = visualisation.shader.shader_lookup['pos_col']
        uniTrans = currentShader.getUniform('projection')

        glUseProgram(currentShader.program)
        glUniformMatrix4fv(uniTrans, 1, GL_FALSE, glm.value_ptr(trans))
        glLineWidth(1.0)
        self.linkbuffer.draw(currentShader)
        glDrawArrays(GL_LINES, 0, self.linkbuffer.vertCount())


        self.nodebuffer.draw(currentShader)
        glDrawArrays(GL_TRIANGLES, 0, self.nodebuffer.vertCount())

        glUseProgram(0)

        day = int(self.valueHolder.key/(24*60*60) )+1
        hr  = int(self.valueHolder.key / (60 * 60)) % (24)
        min = int(self.valueHolder.key % 60)
        tod = 'AM'

        if hr >= 12:
            tod = 'PM'

        hr %= 12
        hr += 1

        if min < 15:
            min = 0

        if min < 30:
            min = 15

        if min <45:
            min = 30
        else:
            min = 45


        text = 'Day ' + str(day) +' '
        text += str(hr).zfill(2) + ':' + str(min).zfill(2) + ' ' +tod
        text += ' (' +str(self.valueHolder.key) +')'

        visualisation.TextRender.addText(800, 880, 16, text,'centre')
