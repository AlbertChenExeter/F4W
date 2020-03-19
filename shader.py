from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GL import shaders

from texture import *

class Shader:
    def __init__(self, vertexCode, pixelCode,attribs):
        self.program  = 0

        if vertexCode is not None:
            self.create(vertexCode, pixelCode,attribs)

    def create(self, vertexCode, pixelCode,attribs):
        self.program =  glCreateProgram()

        vert_shader = shaders.compileShader(vertexCode, GL_VERTEX_SHADER)
        frag_shader = shaders.compileShader(pixelCode, GL_FRAGMENT_SHADER)

        glAttachShader(self.program, vert_shader)
        glAttachShader(self.program, frag_shader)

##        for i in range(0, len(attribs)):
##            glBindAttribLocation(self.program, i, attribs[i] )

        glLinkProgram(self.program)

        if glGetProgramiv(self.program, GL_LINK_STATUS) != GL_TRUE:
            raise RuntimeError(glGetProgramInfoLog(self.program))

        for i in range(0, len(attribs)):
            loc = glGetAttribLocation(self.program, attribs[i] )
            print(attribs[i] +'->' +str(loc))

        return self.program is not 0

    def getUniform(self, label):
        return glGetUniformLocation(self.program, label)

shader_lookup = {}

#################################################################################################
vs_pos = """
#version 330

in vec4 pos;

uniform mat4 projection;

void main() 
{
    gl_Position = (projection * pos);
}
"""

fg_pos = """
#version 330

void main() 
{
   gl_FragColor =  vec4(1.0f,1.0f,1.0f,1.0f);
}
"""

#################################################################################################
vs_pos_col = """
#version 330

uniform mat4 projection;

layout(location = 0) in vec4 position;
layout(location = 1) in vec4 col;

out vec4 out_Color;


void main() 
{
    out_Color = col;
    gl_Position = projection * position;   
}
"""

fg_pos_col = """
#version 330

in vec4 out_Color;

void main() 
{
    gl_FragColor =  out_Color;
}
"""

#################################################################################################
vs_pos_uv_col = """
#version 330

uniform mat4 projection;

layout(location = 0) in vec4 position;
layout(location = 1) in vec2 uv0;
layout(location = 2) in vec4 col;

out vec4 out_Color;
out vec2 out_uv0;

void main() 
{
    out_Color = col;
    out_uv0 = uv0;
    gl_Position = projection * position;   
}
"""

fg_pos_uv_col = """
#version 330

in vec4 out_Color;
in vec2 out_uv0;

uniform sampler2D tex0;

void main() 
{
    vec4 col = texture(tex0, out_uv0) * out_Color;
    
    if(col.a <= 0.99f)
        discard;
    
    gl_FragColor =  col;
}
"""

font = None

def Shader_Init():
    global shader_lookup
    shader_lookup['pos'] = Shader(vs_pos, fg_pos, ['pos','col'])
    shader_lookup['pos_col'] = Shader(vs_pos_col, fg_pos_col, ['position', 'col'])
    shader_lookup['pos_uv_col'] = Shader(vs_pos_uv_col, fg_pos_uv_col, ['position', 'uv0', 'col'])

    global font
    font = Texture('font.png')
