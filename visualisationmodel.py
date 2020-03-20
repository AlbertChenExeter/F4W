from epanetmodel import *
from OpenGL.GL import *
from OpenGL.GLU import *
from epanet_project_reader import NODE_TYPES, LINK_TYPES

class Vector3:
    def __init__(self, x, y,z):
        self.x = x
        self.y = y
        self.z = z

class VisualisationModel:
    def __init__(self,epamodel):
        self.max = Vector3(float('-inf'), float('-inf'), float('-inf'))
        self.min = Vector3(float('inf'), float('inf'), float('inf'))

        type = NODE_TYPES[0]
        for node_index in epamodel.model[type]:
            coord = epamodel.model['coordinates'][node_index]
            junction = epamodel.model[type][node_index]

            if coord['x'] > self.max.x:
                self.max.x = coord['x']

            if coord['x'] < self.min.x:
                self.min.x = coord['x']

            if coord['y'] > self.max.y:
                self.max.y = coord['y']

            if coord['y'] < self.min.y:
                self.min.y = coord['y']

            if junction['Elevation'] > self.max.z:
                self.max.z = junction['Elevation']

            if junction['Elevation'] < self.min.z:
                self.min.z = junction['Elevation']

        self.model_range = Vector3(0, 0, 0)

        self.model_range.x = self.max.x - self.min.x
        self.model_range.y = self.max.y - self.min.y
        self.model_range.z = self.max.z - self.min.z

        self.scale = self.model_range.x

        if self.model_range.y > self.scale:
            self.scale = self.model_range.y

        self.scale = self.scale / 1.0

        self.drawmodel = {}

        for link_type in LINK_TYPES:
            label = LINK_TYPES[link_type]
            if label in epamodel.model:
                for link_index in epamodel.model[label]:

                    if label not in self.drawmodel:
                        self.drawmodel[label] = []

                    data = epamodel.model[label][link_index]

                    c0 = epamodel.model['coordinates'][data['StartNodeIndex']]
                    c1 = epamodel.model['coordinates'][data['EndNodeIndex']]

                    self.drawmodel[label].append((c0['x'], c0['y']))
                    self.drawmodel[label].append((c1['x'], c1['y']))

    def draw(self, screen_res):
        link_cols = {
            'CheckValvePipe': (1.0, 1.0, 0.0),

            'Pump': (1.0, 0.0, 1.0),
            'PRValve': (1.0, 1.0, 1.0),
            'PSValve': (1.0, 1.0, 1.0),
            'PBValve': (1.0, 1.0, 1.0),
            'FCValve': (1.0, 1.0, 1.0),
            'TCValve': (1.0, 1.0, 1.0),
            'GPValve': (1.0, 1.0, 1.0),
            'Pipe': (1.0, 0.0, 0.0),
            'dummy': (0.0, 0.0, 0.0)
        }

        glLineWidth(2.0)
        glBegin(GL_LINES)

        for key in link_cols:
        ##for key in self.drawmodel:
            col = link_cols[key]
            glColor3f(col[0], col[1], col[2])

            if key in self.drawmodel:
                for vert in self.drawmodel[key]:
                    x = ((vert[0] - self.min.x) / self.scale) * screen_res[0]
                    y = ((vert[1] - self.min.y) / self.scale) * screen_res[1]
                    glVertex3f(x, y, 0)

        glEnd()

        glDrawArrays(GL_TRIANGLES, 0, 0);