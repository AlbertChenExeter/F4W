from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GL import shaders

from texture import *
from shader import *
from vertexbuffer import *

import numpy as np
import glm
import math

class Colour:
    def __init__(self,r,g,b,a):
        self.r = r
        self.g = g
        self.b = b
        self.a = a

class TextRenderer:
    def __init__(self):
        self.font = Texture('font.png')
        self.textBuffer = VertexBuffer_POS_UV_COL()
        pass

    def onFrameStart(self):
        self.textBuffer.clear()
        pass

    def onFrameEnd(self):
        self.textBuffer.commit()

        currentShader = shader_lookup['pos_uv_col']
        uniTrans = currentShader.getUniform('projection')

        glUseProgram(currentShader.program)
        trans = glm.ortho(0, 1600, 0,900)
        glUniformMatrix4fv(uniTrans, 1, GL_FALSE, glm.value_ptr(trans))

        self.textBuffer.draw(currentShader)

        glBindTexture(GL_TEXTURE_2D, 1)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
        glDrawArrays(GL_TRIANGLES, 0, self.textBuffer.vertCount())

    def addText(self,x,y, size, text, justification=None):

        currentX = x
        currentY = y

        col = Colour(1,1,1,1)

        for ch in text:
            if ch == ' ':
                currentX += size
            if ch =='\n':
                currentX = x
                currentY -= size

            if ch >' ' and ord(ch) <= 127:

                index = ord(ch)
                u = (index%16)/16.0
                v = 1.0 - (math.floor(index/16)+1)/16.0

                self.textBuffer.set(glm.vec3(currentX, currentY,0),glm.vec2(u,v), col )
                self.textBuffer.set(glm.vec3(currentX+size, currentY,0),glm.vec2(u+(1/16.0),v), col )
                self.textBuffer.set(glm.vec3(currentX+size, currentY+size,0),glm.vec2(u+1/16.0,v+1/16.0), col )

                self.textBuffer.set(glm.vec3(currentX, currentY,0),glm.vec2(u,v), col )
                self.textBuffer.set(glm.vec3(currentX+size, currentY+size,0),glm.vec2(u+(1/16.0),v+(1/16.0)), col )
                self.textBuffer.set(glm.vec3(currentX, currentY+size,0),glm.vec2(u,v+(1/16.0)), col )

                currentX += (size+1)

textRenderer = None