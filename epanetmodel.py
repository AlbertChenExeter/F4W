import epanet.toolkit as en
from typing import NamedTuple
import pandas as pd

import epanet_project_reader as epr


OutputsDynamic = NamedTuple('OutputsDynamic', [
    ('Nodes', pd.DataFrame),
    ('Links', pd.DataFrame)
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
    def __init__(self, filename):
        self.epanet_proj = en.createproject()
        self.model = {}
        self.simulationResult = None
        if filename is not None:
            self.load_model_from_inp(filename)

    def to_string(self):
        result = ''
        for key in self.model:
            result += key + ':' + str(len(self.model[key]))
            result += '\n'
        return result

    def load_model_from_inp(self, filename):
        self.epanet_proj = en.createproject()
        self.model = {}
        try:
            en.open(ph=self.epanet_proj, inpFile=filename,
                    rptFile='report.rpt', outFile='')
            count = epr.get_component_count(self.epanet_proj)

            # Initialise dictionaries
            for key in link_types:
                self.model[link_types[key]] = {}
            for key in node_types:
                self.model[node_types[key]] = {}
            self.model['coordinates'] = {}

            # Get data that is available for all links
            for index in range(1, count.Links + 1):
                data = epr.get_link_common_data(self.epanet_proj, index)
                self.model[link_types[data.Type]][index] = {}
                self.model[link_types[data.Type]][index][
                    'name'] = data.Name
                self.model[link_types[data.Type]][index][
                    'start'] = data.LinkNodeIndices[0]
                self.model[link_types[data.Type]][index][
                    'end'] = data.LinkNodeIndices[1]
                self.model[link_types[data.Type]][index][
                    'start_node_id'] = data.StartNodeID
                self.model[link_types[data.Type]][index][
                    'end_node_id'] = data.EndNodeID
                self.model[link_types[data.Type]][index][
                    'init_status'] = data.InitStatus
                self.model[link_types[data.Type]][index][
                    'k_bulk'] = data.KBulk
                self.model[link_types[data.Type]][index][
                    'k_wall'] = data.KWall

            # Get data that is available for all nodes
            for index in range(1, count.Nodes+1):
                data = epr.get_node_common_data(self.epanet_proj, index)
                self.model['coordinates'][index] = {}
                self.model['coordinates'][index]['x'] = data.Position[0]
                self.model['coordinates'][index]['y'] = data.Position[1]
                self.model[node_types[data.Type]][index] = {}
                self.model[node_types[data.Type]][index][
                    'name'] = data.Name
                self.model[node_types[data.Type]][index][
                    'elevation'] = data.Elevation
                self.model[node_types[data.Type]][index][
                    'init_quality'] = data.InitQuality
                self.model[node_types[data.Type]][index][
                    'source_quality'] = data.SourceQuality
                self.model[node_types[data.Type]][index][
                    'source_pattern'] = data.SourcePattern
                self.model[node_types[data.Type]][index][
                    'source_type'] = data.SourceType

            # Get data that is specific to the component type
            for component in self.model:
                self.populate_component_data(component)

            return True

        except Exception as err:
            raise RuntimeError('Error loading model: {}'.format(err))

    def populate_junctions(self, type: str):
        for index in self.model[type]:
            data = epr.get_node_junction_data(self.epanet_proj, index)
            self.model[type][index]['base_demand'] = data.BaseDemand
            self.model[type][index]['demand_pattern'] = data.DemandPattern
            self.model[type][index]['emitter'] = data.Emitter

    def populate_reservoirs(self, type: str):
        for index in self.model[type]:
            data = epr.get_node_reservoir_data(self.epanet_proj, index)
            self.model[type][index]['head'] = data.Head

    def populate_tanks(self, type: str):
        for index in self.model[type]:
            data = epr.get_node_tank_data(self.epanet_proj, index)
            self.model[type][index]['init_volume'] = data.InitVolume
            self.model[type][index]['max_volume'] = data.MaxVolume
            self.model[type][index]['min_level'] = data.MinLevel
            self.model[type][index]['max_level'] = data.MaxLevel
            self.model[type][index]['diameter'] = data.Diameter
            self.model[type][index]['min_volume'] = data.MinVolume
            self.model[
                type][index]['volume_curve_index'] = data.VolumeCurveIndex
            self.model[type][index]['can_overflow'] = data.CanOverflow
            self.model[type][index]['mix_model'] = data.MixModel
            self.model[type][index]['mix_zone_volume'] = data.MixZoneVolume
            self.model[type][index]['mix_fraction'] = data.MixFraction
            self.model[type][index]['k_bulk'] = data.KBulk

    def populate_pipes(self, type: str):
        for index in self.model[type]:
            data = epr.get_link_pipe_data(self.epanet_proj, index)
            self.model[type][index]['length'] = data.Length
            self.model[type][index]['diameter'] = data.Diameter
            self.model[type][index]['roughness'] = data.Roughness
            self.model[type][index]['minor_loss_coeff'] = data.MinorLossCoeff

    def populate_valves(self, type: str):
        for index in self.model[type]:
            data = epr.get_link_valve_data(self.epanet_proj, index)
            self.model[type][index]['length'] = data.Length
            self.model[type][index]['diameter'] = data.Diameter
            self.model[type][index]['roughness'] = data.Roughness
            self.model[type][index]['minor_loss_coeff'] = data.MinorLossCoeff
            self.model[type][index]['init_setting'] = data.InitSetting

    def populate_pumps(self, type: str):
        for index in self.model[type]:
            data = epr.get_link_pump_data(self.epanet_proj, index)
            self.model[type][index]['init_setting'] = data.InitSetting
            self.model[type][index]['link_pattern'] = data.Pattern
            self.model[type][index]['power_rating'] = data.PowerRating
            self.model[type][index]['h_curve_index'] = data.HCurveIndex
            self.model[type][index]['e_curve_index'] = data.ECurveIndex
            self.model[type][index]['e_cost'] = data.ECost
            self.model[type][index]['e_pattern'] = data.EPattern

    def populate_component_data(self, type: str):
        method_names = {
            'Junction': 'populate_junctions',
            'Reservoir': 'populate_reservoirs',
            'Tank': 'populate_tanks',
            'CheckValvePipe': 'populate_valves',
            'Pipe': 'populate_pipes',
            'Pump': 'populate_pumps',
            'PRValve': 'populate_valves',
            'PSValve': 'populate_valves',
            'PBValve': 'populate_valves',
            'FCValve': 'populate_valves',
            'TCValve': 'populate_valves',
            'GPValve': 'populate_valves'
        }
        method_name = method_names.get(type)
        if method_name:
            method = getattr(self, method_name)
            return method(type)

    def simulate(self):

        count = epr.get_component_count(self.epanet_proj)

        # Initialise results storage
        hydraulic_nodes = pd.DataFrame(columns=[
            'time', 'nodeId', 'pressure', 'demand', 'demandDeficit', 'head',
            'tankLevel', 'tankVolume'])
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
                pressure = en.getnodevalue(
                    ph=self.epanet_proj, index=i + 1, property=en.PRESSURE)
                demand = en.getnodevalue(
                    ph=self.epanet_proj, index=i + 1, property=en.DEMAND)
                demand_deficit = en.getnodevalue(
                    ph=self.epanet_proj, index=i + 1,
                    property=en.DEMANDDEFICIT)
                head = en.getnodevalue(
                    ph=self.epanet_proj, index=i + 1, property=en.HEAD)
                tank_level = en.getnodevalue(
                    ph=self.epanet_proj, index=i + 1, property=en.TANKLEVEL)
                tank_volume = en.getnodevalue(
                    ph=self.epanet_proj, index=i + 1, property=en.TANKVOLUME)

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
                status = en.getlinkvalue(
                    ph=self.epanet_proj, index=i + 1, property=en.STATUS)
                velocity = en.getlinkvalue(
                    ph=self.epanet_proj, index=i + 1, property=en.VELOCITY)
                flow = en.getlinkvalue(
                    ph=self.epanet_proj, index=i + 1, property=en.FLOW)
                pump_state = en.getlinkvalue(
                    ph=self.epanet_proj, index=i + 1, property=en.PUMP_STATE)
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
                quality = en.getnodevalue(
                    ph=self.epanet_proj, index=i + 1, property=en.QUALITY)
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

        self.simulationResult = OutputsDynamic(result_nodes, hydraulic_links)
