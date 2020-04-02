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

import time
import pygame
from pygame.locals import *

from debugmenu import *

class KeyframeController:
    def __init__(self, key_list = None):
        self.ticks_per_step = 10
        self.frame = 0
        self.ticks = 0
        self.key_list = key_list
        self.update_visualisation = False
        self.rebuildVisualisation = True

        self.simulation_data = None
        self.update_simulation = False

    def update_from_simulation(self,simulation_data):
        self.simulation_data = simulation_data

    def update(self, ticks):
        self.ticks += ticks

        if self.ticks_per_step > 0 :
            while self.ticks >= self.ticks_per_step:
                self.update_visualisation = True
                self.update_simulation = True
                self.ticks -= self.ticks_per_step
                self.frame += 1
        else:
            self.frame += 1

        if self.frame >= len(self.key_list):
            self.frame = 0

    def scrub_from_input(self, scrub_frame):
        if scrub_frame is not self.frame:
            self.frame = scrub_frame

            if self.frame >= self.frame_count():
                self.frame = 0

            self.update_visualisation = True

    def frame_count(self):
            return len(self.key_list)

    def get_frame_name(self):
        if self.simulation_data is None:
            if len(self.key_list) > 0:
                return self.key_list[self.frame]
        else:
            if len(self.simulation_data.HydraulicNodes) > 0:
                return list(self.simulation_data.HydraulicNodes)[0]

        return 0


    def get_heading(self):

        raw_time = int(self.get_frame_name())

        #raw_time = 1800+900

        day = int(raw_time / (24 * 60 * 60))
        hr = int(((raw_time - (day * 24*60*60)) / (60 * 60)))%24
        min = (raw_time - ((day*24)+hr)*60*60)/60
        tod = 'AM'

        if hr >= 12:
            tod = 'PM'

        if min < 15:
            min = 0
        else:
            if min < 30:
                min = 15
            else:
                if min < 45:
                    min = 30
                else:
                    min = 45

        text = 'Day ' + str(day+1) + ' '
        text += str(hr).zfill(2) + ':' + str(min).zfill(2) + ' ' + tod
        text += ' (' + str(self.get_frame_name()) + ')'

        return text


class DataSource:
    def __init__(self,datasource_Label=None, attribute_label=None,colour_table=None):
        self.datasource_Label = datasource_Label
        self.attribute_label = attribute_label
        self.colour_table = colour_table

    def get_value(self, keyframe, part_label):
        if part_label in keyframe.simulation_data.HydraulicLinks[keyframe.get_frame_name()]:
            return keyframe.simulation_data.HydraulicLinks[keyframe.get_frame_name()][part_label][self.attribute_label]

        if part_label in keyframe.simulation_data.HydraulicNodes[keyframe.get_frame_name()]:
            return keyframe.simulation_data.HydraulicNodes[keyframe.get_frame_name()][part_label][self.attribute_label]

        raise Exception('not found')

    def get_visualisation(self, keyframe, part_label):

        ##if the data sources and none and there's a colour table entry, return the 1st entry
        if self.datasource_Label is None or self.attribute_label is None:
            if self.colour_table is not None:
                return self.colour_table[0][1]

        if self.datasource_Label is not None and self.attribute_label is not None and self.colour_table is not None:
            index = 0
            val = self.get_value(keyframe,part_label)

            try:
                while self.colour_table[index][0] < val:
                    index += 1
            except:
                return Colour(0, 0, 0)
            return self.colour_table[index][1]

        return Colour(1,1,1)

class SimVisualiser (epanetvisualisation_base):
    def __init__(self,epamodel):
        super().__init__(epamodel)

        self.linkbuffer = None
        self.nodebuffer = None

        self.updateTick = 0
        self.currentSimulationFrame = 0
        self.currentSimulationLabel = ''
        self.ticksPerUpdate = 10
        self.simulationLabel = 'pressure'

        #set up a list of keyframes, assuming all the data sources have the same keyframes ;)
        key_list = list(self.epamodel.inp_proj_result.HydraulicNodes)
        self.keyframe_controller = KeyframeController(key_list)

        lookup_25_to_100 = [
            [25,Colour(0,0,1)],
            [50, Colour(0, 1, 1)],
            [75, Colour(0, 1, 0)],
            [100, Colour(1, 1, 0)],
            [float('inf'), Colour(1, 0, 0)],
        ]

        lookup_01_to_2 = [
            [0.01,Colour(0,0,1)],
            [0.1, Colour(0, 1, 1)],
            [1, Colour(0, 1, 0)],
            [2, Colour(1, 1, 0)],
            [float('inf'), Colour(1, 0, 0)],
        ]

        lookup_quality = [
            [2, Colour(0, 0, 1)],
            [6, Colour(0, 1, 1)],
            [12, Colour(0, 1, 0)],
            [24, Colour(1, 1, 0)],
            [float('inf'), Colour(1, 0, 0)],
        ]


        self.node_datasources = {}
        self.node_datasources['none'] = DataSource(None,None, [[float('inf'), Colour(1, 0, 0)]])


        self.link_datasources = {}
        self.link_datasources['none'] = DataSource(None, None, [[float('inf'), Colour(0, 0, 0)]])

        self.current_node_datasource = 'none'
        self.current_link_datasource = 'none'

        self.buildNodeBuffer()
        self.buildLinkBuffer()

        self.keyframe_controller.rebuildVisualisation = False

    def buildLinkBuffer(self):

        if self.linkbuffer is None:
            self.linkbuffer = visualisation.vertexbuffer.VertexBuffer_POS_COL()

        current_datasource = self.link_datasources[self.current_link_datasource]

        if self.keyframe_controller.rebuildVisualisation is True:
            self.linkbuffer.clearCPUData()

            v0 = glm.vec3()
            v1 = glm.vec3()
            col = Colour(1,1,1)

            for link_type in epr.LINK_TYPES:
                label = epr.LINK_TYPES[link_type]
                if label in self.epamodel.model:
                    for link_index in self.epamodel.model[label]:
                        data = self.epamodel.model[label][link_index]

                        col = current_datasource.get_visualisation(self.keyframe_controller, data['Name'])

                        c0 = self.epamodel.model['coordinates'][data['StartNodeIndex']]

                        v0.x = c0['x']
                        v0.y = c0['y']

                        try:
                            j0 = self.epamodel.model['Junction'][data['StartNodeIndex']]
                            v0.z = j0['elevation']
                        except:
                            v0.z = 0

                        self.linkbuffer.set(v0, col)

                        c1 = self.epamodel.model['coordinates'][data['EndNodeIndex']]
                        v1.x = c1['x']
                        v1.y = c1['y']

                        try:
                            j1 = self.epamodel.model['Junction'][data['EndNodeIndex']]
                            v1.z = j1['elevation']
                        except:
                            v1.z = 0

                        self.linkbuffer.set(glm.vec3(v1.x, v1.y, 0), col)

                        if label == epr.LINK_TYPES[2]: #pump
                            pass

                        if label == epr.LINK_TYPES[3] :  # valve 3,4,5,6,7,8
                            pass
            self.linkbuffer.commit()
        else:
            if self.keyframe_controller.update_visualisation is True:
                self.linkbuffer.colour = []

                for link_type in epr.LINK_TYPES:
                    label = epr.LINK_TYPES[link_type]
                    if label in self.epamodel.model:
                        for link_index in self.epamodel.model[label]:
                            data = self.epamodel.model[label][link_index]

                            col = current_datasource.get_visualisation(self.keyframe_controller, data['Name'])

                            self.linkbuffer.SetColour(col)
                            self.linkbuffer.SetColour(col)

                ##commit colour stream
                data = np.array(self.linkbuffer.colour, dtype=np.float32)

                glBindBuffer(GL_ARRAY_BUFFER, self.linkbuffer.VBO[1])
                glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)

    def buildNodeBuffer(self):
        if self.nodebuffer is None:
            ##create all the geometry required
            self.nodebuffer = visualisation.vertexbuffer.VertexBuffer_POS_COL()

        current_datasource = self.node_datasources[self.current_node_datasource]

        if self.keyframe_controller.rebuildVisualisation is True:
            self.nodebuffer.clearCPUData()

            t0 = time.time()

            for node_type in epr.NODE_TYPES:
                label = epr.NODE_TYPES[node_type]
                if label in self.epamodel.model:
                    for link_index in self.epamodel.model[label]:
                        data = self.epamodel.model[label][link_index]

                        col = current_datasource.get_visualisation(self.keyframe_controller, data['Name'])

                        centre = glm.vec3(data['Position'][0], data['Position'][1], 0)
                        size = (15 * self.model_range.x)/5000.0

                        if label != epr.NODE_TYPES[0]:
                            size *= 2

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

            print('build node vert time:' + str((time.time() - t0) * 1000))
        else:

            if self.keyframe_controller.update_visualisation is True:
                self.nodebuffer.colour = []

                for node_type in epr.NODE_TYPES:
                    label = epr.NODE_TYPES[node_type]
                    if label in self.epamodel.model:
                        for link_index in self.epamodel.model[label]:
                            data = self.epamodel.model[label][link_index]

                            col = current_datasource.get_visualisation(self.keyframe_controller, data['Name'])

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
        pass

    def fill_in_selection_information(self, data):
        text = '\n' + data[0] +' '+ data[1]['Name'] +'\n'
        text += '\nmodel:' +'\n'
        text += str(data)

        key  = data[1]['Name']

        if self.keyframe_controller.simulation_data is not None:
        #data will come from
            try:
                if key in self.epamodel.inp_proj_result.HydraulicLinks[self.keyframe_controller.get_frame_name()]:
                    text += '\n\nHL\n' + str(self.epamodel.inp_proj_result.HydraulicLinks[self.keyframe_controller.get_frame_name()][key])
                    text += '\n'

                if key in self.epamodel.inp_proj_result.HydraulicNodes[self.keyframe_controller.get_frame_name()]:
                    text += '\n\nHN\n' + str(self.epamodel.inp_proj_result.HydraulicNodes[self.keyframe_controller.get_frame_name()][key])
                    text += '\n'
            except Exception as e:
                print('error: ' + str(e))
        else:
            try:
                if key in self.epamodel.inp_proj_result.HydraulicLinks[self.keyframe_controller.get_frame_name()]:
                    text += '\n\nHL\n' + str(self.epamodel.inp_proj_result.HydraulicLinks[self.keyframe_controller.get_frame_name()][key])
                    text += '\n'

                if key in self.epamodel.inp_proj_result.HydraulicNodes[self.keyframe_controller.get_frame_name()]:
                    text += '\n\nHN\n' + str(self.epamodel.inp_proj_result.HydraulicNodes[self.keyframe_controller.get_frame_name()][key])
                    text += '\n'

                if key in self.epamodel.inp_proj_result.QualityLinks[self.keyframe_controller.get_frame_name()]:
                    text += '\n\nQL\n' + str(self.epamodel.inp_proj_result.QualityLinks[self.keyframe_controller.get_frame_name()][key])
                    text += '\n'

                if key in self.epamodel.inp_proj_result.QualityNodes[self.keyframe_controller.get_frame_name()]:
                    text += '\n\nQN\n' + str(self.epamodel.inp_proj_result.QualityNodes[self.keyframe_controller.get_frame_name()][key])
                    text += '\n'
            except Exception as e:
                print('error: ' +str(e))

        text = text.replace(',','\n')

        return text
    def draw(self, world_transform):

        if self.keyframe_controller.update_visualisation is True:
            self.buildNodeBuffer()
            self.buildLinkBuffer()
            self.keyframe_controller.update_visualisation = False

        currentShader = visualisation.shader.shader_lookup['pos_col']
        uniTrans = currentShader.getUniform('projection')

        glUseProgram(currentShader.program)
        glUniformMatrix4fv(uniTrans, 1, GL_FALSE, glm.value_ptr(world_transform))
        glLineWidth(1.0)
        self.linkbuffer.draw(currentShader)
        glDrawArrays(GL_LINES, 0, self.linkbuffer.vertCount())


        self.nodebuffer.draw(currentShader)
        glDrawArrays(GL_TRIANGLES, 0, self.nodebuffer.vertCount())

        glUseProgram(0)

    def get_mouse_object(self,screen_transform, mouse):
        node_types = [2,1,0]
        for node_type in node_types:
            label = epr.NODE_TYPES[node_type]
            if label in self.epamodel.model:
                for link_index in self.epamodel.model[label]:
                    data = self.epamodel.model[label][link_index]

                    centre = glm.vec4(data['Position'][0], data['Position'][1], 0,1)

                    pos = screen_transform * centre

                    pos.x += 1
                    pos.y += 1

                    pos.x *= 1600/2
                    pos.y *= 900/2

                    dist = glm.length(mouse - glm.vec2(pos.x,pos.y))

                    if  dist < 5:
                        return(label, data)

        v0 = glm.vec2()
        v1 = glm.vec2()

        for link_type in epr.LINK_TYPES:
            label = epr.LINK_TYPES[link_type]
            if label in self.epamodel.model:
                for link_index in self.epamodel.model[label]:
                    data = self.epamodel.model[label][link_index]

                    c0 = self.epamodel.model['coordinates'][data['StartNodeIndex']]
                    c1 = self.epamodel.model['coordinates'][data['EndNodeIndex']]

                    v0.x = c0['x']
                    v0.y = c0['y']

                    v1.x = c1['x']
                    v1.y = c1['y']

                    centre = glm.vec4(v0.x +(v1.x - v0.x)/2, v0.y +(v1.y - v0.y)/2,0,1)

                    pos = screen_transform * centre

                    pos.x += 1
                    pos.y += 1

                    pos.x *= 1600 / 2
                    pos.y *= 900 / 2

                    dist = glm.length(mouse - glm.vec2(pos.x, pos.y))

                    if dist < 10:
                        return (label, data)

        return None