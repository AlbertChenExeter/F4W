from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GL import shaders

import numpy as np

class VertexBuffer:
    def __init__(self):
        pass

    def clearCPUData(self):
        self.position = []


class VertexBuffer_POS (VertexBuffer):
    def __init__(self):
        self.position = []
        self.VBO = glGenBuffers(1)

    def commit(self):
        data = np.array(self.position, dtype=np.float32)

        glBindBuffer(GL_ARRAY_BUFFER, self.VBO)
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)

    def draw(self,shader):
        glBindBuffer(GL_ARRAY_BUFFER, self.VBO)
        position = glGetAttribLocation(shader.program, 'position')
        glVertexAttribPointer(position, 3, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(position)

class VertexBuffer_POS_COL(VertexBuffer):
    def __init__(self):
        self.position = []
        self.colour = []
        self.VBO = glGenBuffers(2)

    def clearCPUData(self):
        self.position = []
        self.colour = []

    def set(self,pos,col):
        self.SetPosition(pos.x,pos.y, pos.z)
        self.SetColour(col)

    def SetPosition(self, x,y,z):
        self.position.append(x)
        self.position.append(y)
        self.position.append(z)

    def SetColour(self, r,g,b,a):
        self.colour.append(r)
        self.colour.append(g)
        self.colour.append(b)
        self.colour.append(a)

    def SetColour(self, col):
        self.colour.append(col.r)
        self.colour.append(col.g)
        self.colour.append(col.b)
        self.colour.append(col.a)

    def commit(self):
        data = np.array(self.position, dtype=np.float32)

        glBindBuffer(GL_ARRAY_BUFFER, self.VBO[0])
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)

        data = np.array(self.colour, dtype=np.float32)

        glBindBuffer(GL_ARRAY_BUFFER, self.VBO[1])
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)

    def draw(self,shader):
        glBindBuffer(GL_ARRAY_BUFFER, self.VBO[0])
        position = glGetAttribLocation(shader.program, 'position')
        glVertexAttribPointer(position, 3, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(position)

        colour = glGetAttribLocation(shader.program, 'col')
        if colour is not -1:
            glBindBuffer(GL_ARRAY_BUFFER, self.VBO[1])
            glVertexAttribPointer(colour, 4, GL_FLOAT, GL_FALSE, 0, None)
            glEnableVertexAttribArray(colour)

    def vertCount(self):
        return int (len(self.position)/3)


class VertexBuffer_POS_UV_COL(VertexBuffer):
    def __init__(self):
        self.position = []
        self.uv0 = []
        self.colour = []
        self.VBO = glGenBuffers(3)

    def clear(self):
        self.position = []
        self.uv0 = []
        self.colour = []

    def commit(self):
        data = np.array(self.position, dtype=np.float32)

        glBindBuffer(GL_ARRAY_BUFFER, self.VBO[0])
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)
        glBindBuffer(GL_ARRAY_BUFFER, 0)

        data = np.array(self.colour, dtype=np.float32)

        glBindBuffer(GL_ARRAY_BUFFER, self.VBO[1])
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)
        glBindBuffer(GL_ARRAY_BUFFER, 0)

        data = np.array(self.uv0, dtype=np.float32)

        glBindBuffer(GL_ARRAY_BUFFER, self.VBO[2])
        glBufferData(GL_ARRAY_BUFFER, data.nbytes, data, GL_STATIC_DRAW)
        glBindBuffer(GL_ARRAY_BUFFER, 0)

    def draw(self,shader):
        glBindBuffer(GL_ARRAY_BUFFER, self.VBO[0])
        position = glGetAttribLocation(shader.program, 'position')
        glVertexAttribPointer(position, 3, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(position)

        colour = glGetAttribLocation(shader.program, 'col')
        if colour is not -1:
            glBindBuffer(GL_ARRAY_BUFFER, self.VBO[1])
            glVertexAttribPointer(colour, 4, GL_FLOAT, GL_FALSE, 0, None)
            glEnableVertexAttribArray(colour)

        uv0 = glGetAttribLocation(shader.program, 'uv0')
        if uv0 is not -1:
            glBindBuffer(GL_ARRAY_BUFFER, self.VBO[2])
            glVertexAttribPointer(uv0, 2, GL_FLOAT, GL_FALSE, 0, None)
            glEnableVertexAttribArray(uv0)

    def set(self,pos,uv0,col):
        self.SetPosition(pos.x,pos.y, pos.z)
        self.SetUV0(uv0.x, uv0.y)
        self.SetColour(col.r,col.g,col.b,col.a)

    def SetPosition(self, x,y,z):
        self.position.append(x)
        self.position.append(y)
        self.position.append(z)

    def SetColour(self, r,g,b,a):
        self.colour.append(r)
        self.colour.append(g)
        self.colour.append(b)
        self.colour.append(a)

    def SetUV0(self, u, v):
        self.uv0.append(u)
        self.uv0.append(v)

    def vertCount(self):
        return int (len(self.position)/3)
