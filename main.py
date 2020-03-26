import os
import visualisation
import visualisation.colour as COL
import pygame
from pygame.locals import *

from visualisationmodel import *
from epanetmodel import *
from epanetVisualise2D import *
from epanetVisualise3D import *
from epanetVisualiseFPS3D import *
from epanetVisualiseHistoricSim import *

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

def main():
    count = 0
    pygame.init()
    screen = pygame.display.set_mode(SCREEN_SIZE, HWSURFACE | OPENGL | DOUBLEBUF)

    visualisation.startUp()

    # load model
    epanet_inp_file = 'inputs/WIS309_names_shortened.inp'
    #epanet_inp_file = 'inputs/d-town.inp'
    #epanet_inp_file = 'inputs/net1.inp'
    #epanet_inp_file = 'inputs/EXNET.inp'


    network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
    current_model = EPAnetModel(network_name, epanet_inp_file)

    current_model.simulate_from_inp(True)
    ##no!
    ##current_model.simulate()

    ##visualisationModel = EpanetVisualise2D(current_model)
    visualisationModel = EpanetVisualiseHistoricSim(current_model)
    ##visualisationModel = EpanetVisualise3D(current_model)
    ##visualisationModel = EpanetVisualiseFPS3D(current_model)


    visualisation.TextRender.onFrameStart()

    debug_mode = False
    old_key_state = None

    current_menu = DebugMenu
    while True:

        for event in pygame.event.get():
            if event.type == QUIT:
                return
            if event.type == KEYUP and event.key == K_ESCAPE:
                return

        visualisationModel.update()

        # Clear the screen, and z-buffer
        glClearColor(0.5,0.5,0.2,1)
        ##glClearColor(0.0, 0.0, 0.0, 1)
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
        glViewport(0, 0, SCREEN_SIZE[0], SCREEN_SIZE[1])

        visualisation.TextRender.onFrameStart()
        visualisationModel.draw(SCREEN_SIZE)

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

            if keys[pygame.K_RETURN]:
                current_input['key'] = 'select'
                current_input['held'] = old_key_state[pygame.K_RETURN] is 1

            if keys[pygame.K_BACKSPACE]:
                current_input['key'] = 'cancel'
                current_input['held'] = old_key_state[pygame.K_RETURN] is 1



            if debug_mode == True:
                current_menu = current_menu.update(current_input)
                visualisation.TextRender.addText(10, 850, 16, current_menu.display())

        old_key_state = copy.deepcopy(keys)

        visualisation.TextRender.onFrameEnd()


        pygame.display.flip()

if __name__ == "__main__":
    main()
