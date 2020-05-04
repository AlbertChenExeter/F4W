import glm
import numpy

import visualisation
from visualisation.colour import *

import epanetmodel
import epanet_project_reader as epr

class epanetvisualisation_base:
    def __init__(self,epamodel):
        self.epamodel = epamodel
        self.calculateBoundingVolume(epamodel)

    def update(self):
        pass

    def update(self):
        pass

    def calculateBoundingVolume(self,epamodel):
        self.max = glm.vec3(float('-inf'), float('-inf'), float('-inf'))
        self.min = glm.vec3(float('inf'), float('inf'), float('inf'))

        type = epr.NodeTypes(0).name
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

        self.model_range = glm.vec3(0, 0, 0)

        self.model_range.x = self.max.x - self.min.x
        self.model_range.y = self.max.y - self.min.y
        self.model_range.z = self.max.z - self.min.z

        self.scale = self.model_range.x

        if self.model_range.y > self.scale:
            self.scale = self.model_range.y

        self.scale = self.scale / 1.0
