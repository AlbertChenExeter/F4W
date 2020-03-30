import math

import glm

from visualisation.shader import *
from visualisation.vertexbuffer import *
from visualisation.colour import *
from visualisation.rect import *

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

    def getRect(self,x,y, size,text):
        rect = Rect(x,y,0,0)

        currentX = 0
        currentY = 0

        for ch in text:
            if ch == ' ':
                currentX += size
            if ch =='\n':
                if currentX > rect.w:
                    rect.w = currentX;

                currentY += (size+2)

                if currentY > rect.h:
                    rect.h = currentY;

                currentX = 0

            if ch >' ' and ord(ch) <= 127:
                currentX += (size+1)

        if currentX > rect.w:
            rect.w = currentX;

        if currentY > rect.h:
            rect.h = currentY;

        return rect

    def addText(self,x,y, size, text, justification=None):

        rect = self.getRect(x,y,size,text)

        currentX = x
        currentY = y

        if justification == 'right':
            currentX -= rect.w

        if justification == 'centre':
            currentX -= rect.w/2



        col = Colour(1,1,1,1)

        for ch in text:
            if ch == ' ':
                currentX += size
            if ch =='\n':
                currentX = x
                currentY -= (size+2)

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
