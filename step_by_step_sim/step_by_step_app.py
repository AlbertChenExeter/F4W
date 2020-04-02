import os
import visualisation
import visualisation.colour as COL
import pygame
from pygame.locals import *

from step_by_step_visualisation import *
from visualisationmodel import *
from epanetmodel import *

from OpenGL.GLUT import *
from OpenGL.GL import *
from OpenGL.GL import shaders
import numpy as np


import glm

from timer import *
import copy
from debugmenu import *

rTime = Timer()

SCREEN_SIZE = (1600, 900)
current_model = None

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


def main():
    count = 0
    pygame.init()
    screen = pygame.display.set_mode(SCREEN_SIZE, HWSURFACE | OPENGL | DOUBLEBUF)


    my_menu =  DebugMenuOption('SIM Menu')
    my_menu.add(DebugMenuOption_Float('scale', {'min': 0, 'max': 3200, 'step': 1, 'val': 980}))
    my_menu.add(DebugMenuOption_Float('trans x',  {'min': -8000, 'max': 8000, 'step': 5, 'val': -438}))
    my_menu.add(DebugMenuOption_Float('trans y',  {'min': -8000, 'max': 8000, 'step': 5, 'val': -1757}))
    my_menu.add(DebugMenuOption_Int('sim_delay',  {'min': 1, 'max': 120, 'step': 1, 'val': 30, 'held_input': False}))
    my_menu.add(DebugMenuOption_Bool('picking',  {'val': False}))
    my_menu.add(DebugMenuOption_List('play_mode',  {'list': ['play', 'step', 'single_step'], 'current_entry': 2, 'held_input': False}))
    my_menu.add(DebugMenuOption_Int('step_keyframe',  {'min': 0, 'max': 120, 'step': 1, 'val': 0, 'held_input': True, 'wrap_value': True}))

    my_menu.add(DebugMenuOption_List('node_mode',  {'list': [], 'current_entry': 0, 'held_input': False}))
    my_menu.add(DebugMenuOption_List('link_mode',  {'list': [], 'current_entry': 0, 'held_input': False}))
    my_menu.add(DebugMenuOption_Text('selected_node'))

    DebugMenu.add(my_menu)

    visualisation.startUp()

    # load model
    #epanet_inp_file = '../inputs/WIS309_names_shortened.inp'
    epanet_inp_file = '../inputs/d-town.inp'
    #epanet_inp_file = '../inputs/net1.inp'
    #epanet_inp_file = '../inputs/EXNET.inp'


    network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
    current_model = EPAnetModel(network_name, epanet_inp_file)

    current_model.init_hyd_from_inp()

    visualisationModel = SimVisualiser(current_model)

    visualisationModel.link_datasources['link_flow'] = DataSource('HydraulicLinks', 'flow', lookup_25_to_100)
    visualisationModel.link_datasources['link_velocity'] = DataSource('HydraulicLinks', 'velocity', lookup_01_to_2)
    visualisationModel.node_datasources['junction_pressure'] = DataSource('HydraulicNodes', 'pressure', lookup_25_to_100)
    visualisationModel.node_datasources['junction_demand_deficit'] = DataSource('HydraulicNodes', 'demandDeficit', lookup_25_to_100)
    visualisationModel.node_datasources['tank_level'] = DataSource('HydraulicNodes', 'tankLevel', lookup_25_to_100)
    visualisationModel.node_datasources['tank_volume'] = DataSource('HydraulicNodes', 'tankVolume', lookup_25_to_100)

    #scale range for model
    my_menu.getChild('trans x').setAttrib('value', 0)
    my_menu.getChild('trans x').setAttrib('min',-visualisationModel.model_range.x)
    my_menu.getChild('trans x').setAttrib('max', visualisationModel.model_range.x)
    my_menu.getChild('trans x').setAttrib('step', visualisationModel.model_range.x/500)

    my_menu.getChild('trans y').setAttrib('value', 0)
    my_menu.getChild('trans y').setAttrib('min', -visualisationModel.model_range.y)
    my_menu.getChild('trans y').setAttrib('max', visualisationModel.model_range.y)
    my_menu.getChild('trans y').setAttrib('step', visualisationModel.model_range.y / 500)

    my_menu.getChild('play_mode').value = 2 #start in step mode
    my_menu.getChild('step_keyframe').max = visualisationModel.keyframe_controller.frame_count()

    my_menu.getChild('node_mode').list = list(visualisationModel.node_datasources)
    my_menu.getChild('node_mode').value = 1

    my_menu.getChild('link_mode').list = list(visualisationModel.link_datasources)
    my_menu.getChild('link_mode').value = 1

    visualisationModel.current_node_datasource = my_menu.getChild('node_mode').get_current_entry()
    visualisationModel.current_link_datasource = my_menu.getChild('link_mode').get_current_entry()


    visualisation.TextRender.onFrameStart()

    debug_mode = False
    old_key_state = None

    current_menu = DebugMenu
    while True:

        visualisationModel.keyframe_controller.update(1)

        if visualisationModel.keyframe_controller.update_simulation is True:
            if current_model.inp_proj_hyd_status not in [SimStatus.finished, SimStatus.closed]:
                current_model.simulate_hyd_step_from_inp(True)

            visualisationModel.keyframe_controller.update_simulation = False

        for event in pygame.event.get():
            if event.type == QUIT:
                return
            if event.type == KEYUP and event.key == K_ESCAPE:
                return
            
        if False:
            if my_menu.getChild('play_mode').get_current_entry() is 'play':  # start in play mode
                visualisationModel.keyframe_controller.update(1)
                visualisationModel.keyframe_controller.ticks_per_step = my_menu.getChild('sim_delay').getAttrib('value')

                my_menu.getChild('step_keyframe').value = visualisationModel.keyframe_controller.frame
            else:
                # in scrub mode ...
                my_menu.getChild('step_keyframe').allow_held_input = my_menu.getChild('play_mode').get_current_entry() is not 'single_step'  # start in play mode

                visualisationModel.keyframe_controller.scrub_from_input(my_menu.getChild('step_keyframe').value)

        visualisationModel.current_node_datasource = my_menu.getChild('node_mode').get_current_entry()
        visualisationModel.current_link_datasource = my_menu.getChild('link_mode').get_current_entry()

        visualisationModel.keyframe_controller.update_from_simulation(current_model.inp_proj_result)

        scale = glm.mat4(1)

        scale_mag = my_menu.getChild('scale').getAttrib('value')

        transX = my_menu.getChild('trans x').getAttrib('value')
        transY = my_menu.getChild('trans y').getAttrib('value')

        scale = glm.scale(scale, glm.vec3(scale_mag / visualisationModel.scale, scale_mag / visualisationModel.scale, 1))
        screen_transform = glm.mat4(1.0)
        screen_transform = glm.translate(screen_transform, glm.vec3(-visualisationModel.min.x + (visualisationModel.model_range.x / 2) + transX, -visualisationModel.min.y + (visualisationModel.model_range.y / 2) + transY, 0))
        screen_transform = glm.ortho(0, SCREEN_SIZE[0], 0, SCREEN_SIZE[1]) * scale * screen_transform

        selected_object = None
        my_menu.getChild('selected_node').text = 'None Selected'

        if my_menu.getChild('picking').value is True:
            mouse = glm.vec2(pygame.mouse.get_pos()[0], SCREEN_SIZE[1] - pygame.mouse.get_pos()[1])
            selected_object = visualisationModel.get_mouse_object(screen_transform, mouse)

            if selected_object is not None:
                my_menu.getChild('selected_node').text = visualisationModel.fill_in_selection_information(selected_object)

        # Clear the screen, and z-buffer
        glClearColor(0.5,0.5,0.2,1)
        ##glClearColor(0.0, 0.0, 0.0, 1)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
        glViewport(0, 0, SCREEN_SIZE[0], SCREEN_SIZE[1])

        visualisation.TextRender.onFrameStart()
        visualisationModel.draw(screen_transform)

        visualisation.TextRender.addText(800, 880, 16, str(visualisationModel.keyframe_controller.get_heading()), 'centre')

        rTime.addFrame()

        visualisation.TextRender.addText(1600, 850, 16, str(round(rTime.get()*1000.0,0)),'right')


        keys = pygame.key.get_pressed()  # checking pressed keys

        current_input = {}

        if old_key_state != None:
            if (keys[pygame.K_KP_MINUS] is 1) and (old_key_state[pygame.K_KP_MINUS] is 0):
                debug_mode = not debug_mode

            if keys[pygame.K_LEFT]:
                current_input['key'] = 'left'
                current_input['held'] = old_key_state[pygame.K_LEFT] is 1

            if keys[pygame.K_RIGHT]:
                current_input['key'] = 'right'
                current_input['held'] = old_key_state[pygame.K_RIGHT] is 1

            if keys[pygame.K_UP]:
                current_input['key'] = 'up'
                current_input['held'] = old_key_state[pygame.K_UP] is 1

            if keys[pygame.K_DOWN]:
                current_input['key'] = 'down'
                current_input['held'] = old_key_state[pygame.K_DOWN] is 1

            if keys[pygame.K_KP_ENTER]:
                current_input['key'] = 'select'
                current_input['held'] = old_key_state[pygame.K_KP_ENTER] is 1

            if keys[pygame.K_KP_PLUS]:
                current_input['key'] = 'cancel'
                current_input['held'] = old_key_state[pygame.K_KP_PLUS] is 1

            if debug_mode == True:
                current_menu = current_menu.update(current_input)
                visualisation.TextRender.addText(10, 850, 16, current_menu.display())

        old_key_state = copy.deepcopy(keys)

        visualisation.TextRender.onFrameEnd()


        pygame.display.flip()

if __name__ == "__main__":
    main()
