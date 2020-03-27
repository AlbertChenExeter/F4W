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

class DebugMenuOption_HistSimDetail(DebugMenuOption):
    def __init__(self,name,parent = None, dict=None):
        super().__init__(name,parent,dict)

        self.text = ''

    def onLeft(self, held=False):
        pass

    def onRight(self, held=False):
        pass

    def getName(self):
        return self.text

class HistoricSIM_DebugMenu (DebugMenuOption):
    def __init__(self,name, parent):
        super().__init__(name, parent)

        self.add(DebugMenuOption_Float('scale', self, {'min': 0, 'max': 3200, 'step': 1, 'val': 980}))
        self.add(DebugMenuOption_Float('trans x', self, {'min': -8000, 'max': 8000, 'step': 5, 'val': -438}))
        self.add(DebugMenuOption_Float('trans y', self, {'min': -8000, 'max': 8000, 'step': 5, 'val': -1757}))
        self.add(DebugMenuOption_Int('sim_delay', self, {'min': 1, 'max': 120, 'step': 1, 'val': 30, 'held_input' : False}))
        self.add(DebugMenuOption_Bool('picking', self, {'val': False}))
        self.add(DebugMenuOption_List('play_mode', self, {'list': ['play','step','single_step'], 'current_entry': 2, 'held_input': False}))
        self.add(DebugMenuOption_Int('step_keyframe', self, {'min': 0, 'max': 120, 'step': 1, 'val': 0, 'held_input': True, 'wrap_value' : True}))

        self.add(DebugMenuOption_List('node_mode', self, {'list': [], 'current_entry':0, 'held_input': False}))
        self.add(DebugMenuOption_List('link_mode', self, {'list': [], 'current_entry':0, 'held_input': False}))
        self.add(DebugMenuOption_HistSimDetail('selected_node', self))



historic_sim_menu_name = 'Historic SIM'
DebugMenu.add( HistoricSIM_DebugMenu(historic_sim_menu_name, DebugMenu))


class KeyframeController:
    def __init__(self, key_list = None):
        self.ticks_per_step = 10
        self.frame = 0
        self.ticks = 0
        self.key_list = key_list
        self.update_visualisation = False
        self.rebuildVisualisation = True

    def update(self, ticks):
        self.ticks += ticks

        if self.ticks_per_step > 0 :
            while self.ticks >= self.ticks_per_step:
                self.update_visualisation = True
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
        return self.key_list[self.frame]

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
    def __init__(self,data=None, data_label=None,colour_table=None):
        self.data = data
        self.label = data_label
        self.colour_table = colour_table

    def get_value(self, frame_label, part_label):
        return self.data[frame_label][part_label][self.label]

    def get_visualisation(self, frame_label, part_label):

        ##if the data sources and none and there's a colour table entry, return the 1st entry
        if self.data is None or self.label is None:
            if self.colour_table is not None:
                return self.colour_table[0][1]

        if self.data is not None and self.label is not None and self.colour_table is not None:
            index = 0
            val = self.get_value(frame_label,part_label)

            try:
                while self.colour_table[index][0] < val:
                    index += 1
            except:
                return Colour(0, 0, 0)
            return self.colour_table[index][1]

        return Colour(1,1,1)

class HistoricSIM (epanetvisualisation_base):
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
        self.node_datasources['junction_pressure'] = DataSource(self.epamodel.inp_proj_result.HydraulicNodes, 'pressure',lookup_25_to_100)
        self.node_datasources['quality'] = DataSource(self.epamodel.inp_proj_result.QualityNodes, 'quality',lookup_quality)
        self.node_datasources['junction_demand_deficit'] = DataSource(self.epamodel.inp_proj_result.HydraulicNodes, 'demandDeficit',lookup_25_to_100)
        self.node_datasources['tank_level'] = DataSource(self.epamodel.inp_proj_result.HydraulicNodes, 'tankLevel',lookup_25_to_100)
        self.node_datasources['tank_volume'] = DataSource(self.epamodel.inp_proj_result.HydraulicNodes, 'tankVolume', lookup_25_to_100)


        self.link_datasources = {}
        self.link_datasources['none'] = DataSource(None, None, [[float('inf'), Colour(0, 0, 0)]])
        self.link_datasources['link_flow'] = DataSource(self.epamodel.inp_proj_result.HydraulicLinks, 'flow',lookup_25_to_100)
        self.link_datasources['link_velocity'] = DataSource(self.epamodel.inp_proj_result.HydraulicLinks, 'velocity', lookup_01_to_2)
        self.link_datasources['quality'] = DataSource(self.epamodel.inp_proj_result.QualityLinks, 'quality',lookup_quality)

        ##TODO
        #1 valve status -> HydraulicLinks.status
        #2 pump state -> HydraulicLinks.pumpState


        DebugMenu.getChild(historic_sim_menu_name).getChild('node_mode').list = list(self.node_datasources)
        DebugMenu.getChild(historic_sim_menu_name).getChild('node_mode').value = 0

        DebugMenu.getChild(historic_sim_menu_name).getChild('link_mode').list = list(self.link_datasources)
        DebugMenu.getChild(historic_sim_menu_name).getChild('link_mode').value = 0

        self.current_node_datasource = DebugMenu.getChild(historic_sim_menu_name).getChild('node_mode').get_current_entry()
        self.current_link_datasource = DebugMenu.getChild(historic_sim_menu_name).getChild('link_mode').get_current_entry()


        self.buildNodeBuffer()
        self.buildLinkBuffer()

        self.keyframe_controller.rebuildVisualisation = False

        #scale range for model
        DebugMenu.getChild(historic_sim_menu_name).getChild('trans x').setAttrib('value', 0)
        DebugMenu.getChild(historic_sim_menu_name).getChild('trans x').setAttrib('min',-self.model_range.x)
        DebugMenu.getChild(historic_sim_menu_name).getChild('trans x').setAttrib('max', self.model_range.x)
        DebugMenu.getChild(historic_sim_menu_name).getChild('trans x').setAttrib('step', self.model_range.x/500)

        DebugMenu.getChild(historic_sim_menu_name).getChild('trans y').setAttrib('value', 0)
        DebugMenu.getChild(historic_sim_menu_name).getChild('trans y').setAttrib('min', -self.model_range.y)
        DebugMenu.getChild(historic_sim_menu_name).getChild('trans y').setAttrib('max', self.model_range.y)
        DebugMenu.getChild(historic_sim_menu_name).getChild('trans y').setAttrib('step', self.model_range.y / 500)

        DebugMenu.getChild(historic_sim_menu_name).getChild('play_mode').value = 2 #start in step mode
        DebugMenu.getChild(historic_sim_menu_name).getChild('step_keyframe').max = self.keyframe_controller.frame_count()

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

                        col = current_datasource.get_visualisation(self.keyframe_controller.get_frame_name(), data['Name'])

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

                            col = current_datasource.get_visualisation(self.keyframe_controller.get_frame_name(), data['Name'])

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

                        col = current_datasource.get_visualisation(self.keyframe_controller.get_frame_name(), data['Name'])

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

                            col = current_datasource.get_visualisation(self.keyframe_controller.get_frame_name(), data['Name'])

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

        if DebugMenu.getChild(historic_sim_menu_name).getChild('play_mode').get_current_entry() is 'play':  # start in play mode
            self.keyframe_controller.update(1)
            self.keyframe_controller.ticks_per_step = DebugMenu.getChild(historic_sim_menu_name).getChild('sim_delay').getAttrib('value')

            DebugMenu.getChild(historic_sim_menu_name).getChild('step_keyframe').value = self.keyframe_controller.frame
        else:
            #in scrub mode ...
            DebugMenu.getChild(historic_sim_menu_name).getChild('step_keyframe').allow_held_input = DebugMenu.getChild(historic_sim_menu_name).getChild('play_mode').get_current_entry() is not 'single_step'  # start in play mode

            self.keyframe_controller.scrub_from_input(DebugMenu.getChild(historic_sim_menu_name).getChild('step_keyframe').value)

        self.current_node_datasource = DebugMenu.getChild(historic_sim_menu_name).getChild('node_mode').get_current_entry()
        self.current_link_datasource = DebugMenu.getChild(historic_sim_menu_name).getChild('link_mode').get_current_entry()

    def fill_in_selection_information(self, label, data):
        text = '\n' + label +' '+ data['Name'] +'\n'
        text += '\nmodel:' +'\n'
        text += str(data)

        try:
            if data['Name'] in self.epamodel.inp_proj_result.HydraulicLinks[self.keyframe_controller.get_frame_name()]:
                text += '\n\nHL\n' + str(self.epamodel.inp_proj_result.HydraulicLinks[self.keyframe_controller.get_frame_name()][data['Name']])
                text += '\n'

            if data['Name'] in self.epamodel.inp_proj_result.HydraulicNodes[self.keyframe_controller.get_frame_name()]:
                text += '\n\nHN\n' + str(self.epamodel.inp_proj_result.HydraulicNodes[self.keyframe_controller.get_frame_name()][data['Name']])
                text += '\n'

            if data['Name'] in self.epamodel.inp_proj_result.QualityLinks[self.keyframe_controller.get_frame_name()]:
                text += '\n\nQL\n' + str(self.epamodel.inp_proj_result.QualityLinks[self.keyframe_controller.get_frame_name()][data['Name']])
                text += '\n'

            if data['Name'] in self.epamodel.inp_proj_result.QualityNodes[self.keyframe_controller.get_frame_name()]:
                text += '\n\nQN\n' + str(self.epamodel.inp_proj_result.QualityNodes[self.keyframe_controller.get_frame_name()][data['Name']])
                text += '\n'
        except Exception as e:
            print('error: ' +str(e))

        text = text.replace(',','\n')

        DebugMenu.getChild(historic_sim_menu_name).getChild('selected_node').text = text
    def draw(self, screen_res):

        if self.keyframe_controller.update_visualisation is True:
            self.buildNodeBuffer()
            self.buildLinkBuffer()
            self.keyframe_controller.update_visualisation = False

        scale = glm.mat4(1)

        scale_mag = DebugMenu.getChild(historic_sim_menu_name).getChild('scale').getAttrib('value')

        transX = DebugMenu.getChild(historic_sim_menu_name).getChild('trans x').getAttrib('value')
        transY = DebugMenu.getChild(historic_sim_menu_name).getChild('trans y').getAttrib('value')

        scale = glm.scale(scale,glm.vec3(scale_mag/self.scale, scale_mag/self.scale,1))
        trans = glm.mat4(1.0)
        trans = glm.translate(trans, glm.vec3(-self.min.x + (self.model_range.x / 2) + transX,  -self.min.y + (self.model_range.y / 2) + transY, 0))
        trans = glm.ortho(0,screen_res[0],0,screen_res[1]) * scale * trans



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

        visualisation.TextRender.addText(800, 880, 16, str(self.keyframe_controller.get_heading()), 'centre')

        mouse = glm.vec2(pygame.mouse.get_pos()[0], 900-pygame.mouse.get_pos()[1])

        ##visualisation.TextRender.addText(mouse.x, mouse.y, 10, str(round(mouse.x,0)) +':'+str(round(mouse.y,0)), 'centre')

        DebugMenu.getChild(historic_sim_menu_name).getChild('selected_node').text = 'no selection'

        if DebugMenu.getChild(historic_sim_menu_name).getChild('picking').value == False:
            return

        node_types = [2,1,0]
        for node_type in node_types: #epr.NODE_TYPES:
            label = epr.NODE_TYPES[node_type]
            if label in self.epamodel.model:
                for link_index in self.epamodel.model[label]:
                    data = self.epamodel.model[label][link_index]

                    centre = glm.vec4(data['Position'][0], data['Position'][1], 0,1)

                    pos = trans * centre

                    pos.x += 1
                    pos.y += 1

                    pos.x *= 1600/2
                    pos.y *= 900/2

                    dist = glm.length(mouse - glm.vec2(pos.x,pos.y))

                    if  dist < 5:
                        visualisation.TextRender.addText(pos.x, pos.y, 8, label+ ' ' + data['Name'], 'centre')
                        self.fill_in_selection_information(label, data)
                        return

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

                    pos = trans * centre

                    pos.x += 1
                    pos.y += 1

                    pos.x *= 1600 / 2
                    pos.y *= 900 / 2

                    dist = glm.length(mouse - glm.vec2(pos.x, pos.y))

                    if dist < 10:
                        visualisation.TextRender.addText(pos.x, pos.y, 8, label+ ' ' + data['Name'], 'centre')
                        self.fill_in_selection_information(label, data)
                        return