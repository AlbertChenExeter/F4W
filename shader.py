from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GL import shaders

import numpy as np

class Shader:
    def __init__(self):
        self.program  = 0

    def create(self, vertexCode, pixelCode):
        vertexshader = shaders.compileShader(vertexCode, GL_VERTEX_SHADER)
        fragmentshader = shaders.compileShader(pixelCode, GL_FRAGMENT_SHADER)

        self.program = shaders.compileProgram(vertexshader, fragmentshader)

        return self.program is not 0
