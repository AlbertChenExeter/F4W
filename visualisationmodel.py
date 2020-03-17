from epanetmodel import *
from OpenGL.GL import *
from OpenGL.GLU import *

class Vector3:
    def __init__(self, x, y,z):
        self.x = x
        self.y = y
        self.z = z


class VisualisationModel:
    def __init__(self,epamodel):
        self.max = Vector3(float('-inf'), float('-inf'), float('-inf'))
        self.min = Vector3(float('inf'), float('inf'), float('inf'))

        for label in epamodel.model['coords']:
            coord = epamodel.model['coords'][label]
            junction = epamodel.model['junctions'][label]

            if coord['x'] > self.max.x:
                self.max.x = coord['x']

            if coord['x'] < self.min.x:
                self.min.x = coord['x']

            if coord['y'] > self.max.y:
                self.max.y = coord['y']

            if coord['y'] < self.min.y:
                self.min.y = coord['y']

            if junction['elevation'] > self.max.z:
                self.max.z = junction['elevation']

            if junction['elevation'] < self.min.z:
                self.min.z = junction['elevation']

        self.model_range = Vector3(0, 0, 0)

        self.model_range.x = self.max.x - self.min.x
        self.model_range.y = self.max.y - self.min.y
        self.model_range.z = self.max.z - self.min.z

        self.scale = self.model_range.x

        if self.model_range.y > self.scale:
            self.scale = self.model_range.y

        self.scale = self.scale / 1.0

        self.drawmodel = []

        for link in epamodel.model['links']:
            glColor3f(1, 0, 0)
            data = epamodel.model['links'][link]

            c0 = epamodel.model['coords'][data['start']]
            c1 = epamodel.model['coords'][data['end']]

            self.drawmodel.append( (c0['x'], c0['y']) )
            self.drawmodel.append((c1['x'], c1['y']))

    def draw(self,screen_res):
        glLineWidth(1.0)
        glBegin(GL_LINES)

        if True:
            # 'efficent' scene drawing?
            for index in range(0, len(self.drawmodel), 2):
                glColor3f(1, 0, 0)

                x = ((self.drawmodel[index][0] - self.min.x) / self.scale) * screen_res[0]
                y = ((self.drawmodel[index][1] - self.min.y) / self.scale) * screen_res[1]
                glVertex3f(x, y, 0)

                x = ((self.drawmodel[index + 1][0] - self.min.x) / self.scale) * screen_res[0]
                y = ((self.drawmodel[index + 1][1] - self.min.y) / self.scale) * screen_res[1]
                glVertex3f(x, y, 0)

        else:
            for link in model['links']:
                glColor3f(1, 0, 0)
                data = model['links'][link]

                c0 = model['coords'][data['start']]
                c1 = model['coords'][data['end']]

                x = ((c0['x'] - min.x) / scale) * screen_res[0]
                y = ((c0['y'] - min.y) / scale) * screen_res[1]
                glVertex3f(x, y, 0)

                x = ((c1['x'] - min.x) / scale) * screen_res[0]
                y = ((c1['y'] - min.y) / scale) * screen_res[1]
                glVertex3f(x, y, 0)

        glEnd()