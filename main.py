import os
import epanet.toolkit as en
from epanetmodel import *
from visualisationmodel import *

SCREEN_SIZE = (1600, 900)

from OpenGL.GL import *
from OpenGL.GLU import *

import pygame
from pygame.locals import *

from timer import *

rTime = Timer();

def init():
    glEnable(GL_DEPTH_TEST)

    glShadeModel(GL_FLAT)
    glClearColor(0.0, 0.0, 0.0, 0.0)

    glEnable(GL_COLOR_MATERIAL)
    #glCullFace(GL_CCW)



current_model = None

class TextRectException:
    def __init__(self, message=None):
            self.message = message

    def __str__(self):
        return self.message

def multiLineSurface(string, font, rect, fontColour, BGColour, justification=0):
    """Returns a surface containing the passed text string, reformatted
    to fit within the given rect, word-wrapping as necessary. The text
    will be anti-aliased.

    Parameters
    ----------
    string - the text you wish to render. \n begins a new line.
    font - a Font object
    rect - a rect style giving the size of the surface requested.
    fontColour - a three-byte tuple of the rgb value of the
             text color. ex (0, 0, 0) = BLACK
    BGColour - a three-byte tuple of the rgb value of the surface.
    justification - 0 (default) left-justified
                1 horizontally centered
                2 right-justified

    Returns
    -------
    Success - a surface object with the text rendered onto it.
    Failure - raises a TextRectException if the text won't fit onto the surface.
    """

    finalLines = []
    requestedLines = string.splitlines()
    # Create a series of lines that will fit on the provided
    # rectangle.
    for requestedLine in requestedLines:
        if font.size(requestedLine)[0] > rect.width:
            words = requestedLine.split(' ')
            # if any of our words are too long to fit, return.
            for word in words:
                if font.size(word)[0] >= rect.width:
                    raise TextRectException("The word " + word + " is too long to fit in the rect passed.")
            # Start a new line
            accumulatedLine = ""
            for word in words:
                testLine = accumulatedLine + word + " "
                # Build the line while the words fit.
                if font.size(testLine)[0] < rect.width:
                    accumulatedLine = testLine
                else:
                    finalLines.append(accumulatedLine)
                    accumulatedLine = word + " "
            finalLines.append(accumulatedLine)
        else:
            finalLines.append(requestedLine)

    # Let's try to write the text out on the surface.
    surface = pygame.Surface(rect.size)
    surface.fill(BGColour)
    accumulatedHeight = 0
    for line in finalLines:
        if accumulatedHeight + font.size(line)[1] >= rect.height:
            raise TextRectException("Once word-wrapped, the text string was too tall to fit in the rect.")
        if line != "":
            tempSurface = font.render(line, 1, fontColour)
        if justification == 0:
            surface.blit(tempSurface, (0, accumulatedHeight))
        elif justification == 1:
            surface.blit(tempSurface, ((rect.width - tempSurface.get_width()) / 2, accumulatedHeight))
        elif justification == 2:
            surface.blit(tempSurface, (rect.width - tempSurface.get_width(), accumulatedHeight))
        else:
            raise TextRectException("Invalid justification argument: " + str(justification))
    accumulatedHeight += font.size(line)[1]
    return surface

def drawText(x, y,size, text):
    font = pygame.font.Font(None, size)

    temp_str = ''

    for ch in text:
        if ch == '\n':
            ##do stuff
            position = (x, y, 0)
            textSurface = font.render(temp_str, True, (255, 255, 255, 255), (0, 0, 0, 0))
            textData = pygame.image.tostring(textSurface, "RGBA", True)
            glRasterPos3d(*position)
            glDrawPixels(textSurface.get_width(), textSurface.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, textData)
            y -= size
            temp_str = ''
        else:
            temp_str += ch

    if len(temp_str) > 0:
        position = (x, y, 0)
        textSurface = font.render(temp_str, True, (255, 255, 255, 255), (0, 0, 0, 0))
        textData = pygame.image.tostring(textSurface, "RGBA", True)
        glRasterPos3d(*position)
        glDrawPixels(textSurface.get_width(), textSurface.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, textData)


def main():
    pygame.init()
    screen = pygame.display.set_mode(SCREEN_SIZE, HWSURFACE | OPENGL | DOUBLEBUF)

    init()

    # load model
    epanet_inp_file = 'inputs/WIS309_names_shortened.inp'
    # epanet_inp_file = 'inputs/d-town.inp'
    # epanet_inp_file = 'inputs/net1.inp'
    network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
    current_model = EPAnetModel(network_name, epanet_inp_file)

    ##no! current_model.simulate()

    visualisationModel = VisualisationModel(current_model)


    offsetX = 0
    offsetY = 0


    while True:

        for event in pygame.event.get():
            if event.type == QUIT:
                return
            if event.type == KEYUP and event.key == K_ESCAPE:
                return

        keys = pygame.key.get_pressed()  # checking pressed keys
        if keys[pygame.K_LEFT]:
            offsetX -= 1
        if keys[pygame.K_RIGHT]:
            offsetX += 1

        if keys[pygame.K_UP]:
            offsetY -= 1
        if keys[pygame.K_DOWN]:
            offsetY += 1

        # Clear the screen, and z-buffer
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);

        glViewport(0, 0, SCREEN_SIZE[0], SCREEN_SIZE[1])


        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        glOrtho(0.0, SCREEN_SIZE[0], 0.0,  SCREEN_SIZE[1], 0.0, 1.0)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        glTranslate(offsetX, offsetY,0)

        visualisationModel.draw(SCREEN_SIZE)

        drawText(10,850,30, current_model.to_string() )

        rTime.addFrame()

        drawText(1500, 850, 30, str(round(rTime.get()*1000.0,2)))

            # Show the screen
        pygame.display.flip()

if __name__ == "__main__":
    main()