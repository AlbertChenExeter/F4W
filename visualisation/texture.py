from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GL import shaders

import pygame
from pygame.locals import *

class Texture:
    def __init__(self,image):
        textureSurface = pygame.image.load(image)

        textureData = pygame.image.tostring(textureSurface, "RGBA", 1)

        self.width = textureSurface.get_width()
        self.height = textureSurface.get_height()

        self.texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, self.texture)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, self.width, self.height, 0, GL_RGBA,
                     GL_UNSIGNED_BYTE, textureData)
