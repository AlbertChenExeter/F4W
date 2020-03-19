from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GL import shaders

import numpy as np

class VertexBuffer:
    def __init__(self):
        pass


class VertexBuffer_POS (VertexBuffer):
    def __init__(self):
        self.position = []
        self.VBO = glGenBuffers(1)

    def commit(self):
        data = np.array(self.position, dtype=np.float32)

        glBindBuffer(GL_ARRAY_BUFFER, self.VBO)
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)

    def draw(self,program):
        position = glGetAttribLocation(self.program, 'position')
        glVertexAttribPointer(position, 3, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(position)