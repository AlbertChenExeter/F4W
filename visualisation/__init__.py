import visualisation.colour
import visualisation.rect
import visualisation.shader
import visualisation.texture
import visualisation.textrenderer

TextRender = None
def startUp():
    visualisation.shader.Shader_Init()

    global TextRender
    TextRender = visualisation.textrenderer.TextRenderer()

