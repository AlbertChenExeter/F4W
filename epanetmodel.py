import os
import epanet.toolkit as en
from typing import NamedTuple
import pandas as pd

OutputsDynamic = NamedTuple('OutputsDynamic', [
    ('Nodes', pd.DataFrame),
    ('Links', pd.DataFrame)
])

Count = NamedTuple('Count', [
    ('Nodes', int),
    ('Links', int)
])

link_types = {
    0: 'CheckValvePipe',
    1: 'Pipe',
    2: 'Pump',
    3: 'PRValve',
    4: 'PSValve',
    5: 'PBValve',
    6: 'FCValve',
    7: 'TCValve',
    8: 'GPValve'
}

node_types = {
    0: 'Junction',
    1: 'Reservoir',
    2: 'Tank'
}




class EPAnetModel:
    def __init__(self,filename):
        self.epanet_proj = en.createproject()
        self.model = {}
        self.simulationResult = None

        if filename is not None:
            self.loadModel(filename)

    def ToString(self):
        result = ''

        for key in self.model:
            result += key +':' + str( len(self.model[key]))
            result += '\n'

        return result

    def loadModel(self, filename):
        self.epanet_proj = en.createproject()

        self.model = {}

        try:
            en.open(ph=self.epanet_proj, inpFile=filename, rptFile='report.rpt', outFile='output.out')

            for key in link_types:
                self.model[link_types[key]] = {}

            num_links = en.getcount(self.epanet_proj, en.LINKCOUNT)
            for index in range(1, num_links+1):
                type = en.getlinktype(self.epanet_proj, index)
                link = en.getlinkid(self.epanet_proj, index)
                data = en.getlinknodes(self.epanet_proj, index)

                self.model[link_types[type]][link] = {}
                self.model[link_types[type]][link]['start'] =  en.getnodeid(self.epanet_proj,data[0])
                self.model[link_types[type]][link]['end'] =  en.getnodeid(self.epanet_proj,data[1])

            self.model['coordinates'] = {}
            num_nodes = en.getcount(ph=self.epanet_proj, object=en.NODECOUNT)
            for index in range(1, num_nodes+1):
                name = en.getnodeid(self.epanet_proj, index)
                pos = en.getcoord(self.epanet_proj, index)
                type = en.getnodetype(self.epanet_proj, index)

                self.model['coordinates'][name] = {}
                self.model['coordinates'][name]['x'] = pos[0]
                self.model['coordinates'][name]['y'] = pos[1]

            nodetype_lookups = {en.JUNCTION: 0,
                     en.RESERVOIR: 1,
                     en.TANK:2
            }

            model_data = {}
            num_junctions = en.getcount(self.epanet_proj, en.JUNCTION)
            for index in range(1, num_junctions+1):
                name = en.getnodeid(self.epanet_proj, index)
                elevation = en.getnodevalue(self.epanet_proj,index,en.ELEVATION)
                demand = en.getnodevalue(self.epanet_proj,index,en.BASEDEMAND)
                pattern = en.getnodevalue(self.epanet_proj, index, en.PATTERN)

                model_data[name] = {}
                model_data[name]['elevation'] = elevation
            self.model[node_types[0]] = model_data

            return True

        except Exception as err:
            print(err)
            return False

    def component_count(self) -> Count:
        num_nodes = en.getcount(ph=self.epanet_proj, object=en.NODECOUNT)
        num_links = en.getcount(ph=self.epanet_proj, object=en.LINKCOUNT)
        return Count(num_nodes, num_links)

    def simulate(self):

        count = self.component_count()

        # Initialise results storage
        hydraulic_nodes = pd.DataFrame(columns=[
            'time', 'nodeId', 'pressure', 'demand', 'demandDeficit', 'head', 'tankLevel', 'tankVolume'])
        quality_nodes = pd.DataFrame(columns=[
            'time', 'nodeId', 'quality'])
        hydraulic_links = pd.DataFrame(columns=[
            'time', 'linkId', 'status', 'velocity', 'flow', 'pumpState'])

        # Run hydraulic simulation
        en.openH(ph=self.epanet_proj)
        en.initH(ph=self.epanet_proj, initFlag=1)

        while True:
            en.runH(ph=self.epanet_proj)
            time = en.gettimeparam(self.epanet_proj, en.HTIME)
            for i in range(count.Nodes):
                node_id = en.getnodeid(ph=self.epanet_proj, index=i + 1)
                pressure = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.PRESSURE)
                demand = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.DEMAND)
                demand_deficit = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.DEMANDDEFICIT)
                head = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.HEAD)
                tank_level = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.TANKLEVEL)
                tank_volume = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.TANKVOLUME)

                hydraulic_nodes = hydraulic_nodes.append(
                    {'time': time,
                     'nodeId': node_id,
                     'pressure': pressure,
                     'demand': demand,
                     'demandDeficit': demand_deficit,
                     'head': head,
                     'tankLevel': tank_level,
                     'tankVolume': tank_volume},
                    ignore_index=True)
            for i in range(count.Links):
                link_id = en.getlinkid(ph=self.epanet_proj, index=i + 1)
                status = en.getlinkvalue(ph=self.epanet_proj, index=i + 1, property=en.STATUS)
                velocity = en.getlinkvalue(ph=self.epanet_proj, index=i + 1, property=en.VELOCITY)
                flow = en.getlinkvalue(ph=self.epanet_proj, index=i + 1, property=en.FLOW)
                pump_state = en.getlinkvalue(ph=self.epanet_proj, index=i + 1, property=en.PUMP_STATE)
                hydraulic_links = hydraulic_links.append(
                    {'time': time,
                     'linkId': link_id,
                     'status': status,
                     'velocity': velocity,
                     'flow': flow,
                     'pumpState': pump_state},
                    ignore_index=True)
            t = en.nextH(ph=self.epanet_proj)
            if t <= 0:
                break
        en.closeH(ph=self.epanet_proj)

        # Run quality simulation
        en.openQ(ph=self.epanet_proj)
        en.initQ(ph=self.epanet_proj, saveFlag=0)
        while True:
            en.runQ(ph=self.epanet_proj)
            time = en.gettimeparam(self.epanet_proj, en.QTIME)
            for i in range(count.Nodes):
                node_id = en.getnodeid(ph=self.epanet_proj, index=i + 1)
                quality = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.QUALITY)
                quality_nodes = quality_nodes.append(
                    {'time': time,
                     'nodeId': node_id,
                     'quality': quality},
                    ignore_index=True)
            t = en.nextQ(ph=self.epanet_proj)
            if t <= 0:
                break
        en.closeQ(ph=self.epanet_proj)

        # Close project
        en.close(ph=self.epanet_proj)

        # Combine hydraulic and quality results
        result_nodes = pd.concat([hydraulic_nodes, quality_nodes], axis=1)
        result_nodes = result_nodes.loc[:, ~result_nodes.columns.duplicated()]

        self.simulationResult =  OutputsDynamic(result_nodes, hydraulic_links)
