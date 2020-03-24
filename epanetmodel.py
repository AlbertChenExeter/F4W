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


class SimRange:
    def __init__(self):
        self.min = float('inf')
        self.max = float('-inf')

    def add(self, val):
        if val < self.min:
            self.min = val

        if val > self.max:
            self.max = val

    def get(self, val):
        return ((val-self.min) / (self.max - self.min))


class EPAnetModel:
    def __init__(self,filename):
        self.epanet_proj = en.createproject()
        self.model = {}
        self.simulationResult = None
        self.simulationRange = {}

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

        self.simulationRange = {}
        self.simulationRange['quality'] = SimRange()
        self.simulationRange['pressure'] = SimRange()

        try:
            en.open(ph=self.epanet_proj, inpFile=filename, rptFile='report.rpt', outFile='output.out')
            count = self.component_count()

            # Initialise dictionaries
            for key in link_types:
                self.model[link_types[key]] = {}
            for key in node_types:
                self.model[node_types[key]] = {}
            self.model['coordinates'] = {}
            self.model['coordinates_lookup'] = {}

            # Get data that is available for all links
            for index in range(1, count.Links + 1):
                name = en.getlinkid(self.epanet_proj, index)
                type = en.getlinktype(self.epanet_proj, index)
                link_node_indices = en.getlinknodes(self.epanet_proj, index)
                start_node_id = en.getnodeid(self.epanet_proj, link_node_indices[0])
                end_node_id = en.getnodeid(self.epanet_proj, link_node_indices[1])
                init_status = en.getlinkvalue(self.epanet_proj, index, en.INITSTATUS)
                k_bulk = en.getlinkvalue(self.epanet_proj, index, en.KBULK)
                k_wall = en.getlinkvalue(self.epanet_proj, index, en.KWALL)
                self.model[link_types[type]][index] = {}
                self.model[link_types[type]][index]['name'] = name
                self.model[link_types[type]][index]['start'] = link_node_indices[0]
                self.model[link_types[type]][index]['end'] =  link_node_indices[1]
                self.model[link_types[type]][index]['start_node_id'] = start_node_id
                self.model[link_types[type]][index]['end_node_id'] =  end_node_id
                self.model[link_types[type]][index]['init_status'] =  init_status
                self.model[link_types[type]][index]['k_bulk'] =  k_bulk
                self.model[link_types[type]][index]['k_wall'] =  k_wall

            # Get data that is available for all nodes
            for index in range(1, count.Nodes+1):
                name = en.getnodeid(self.epanet_proj, index)
                type = en.getnodetype(self.epanet_proj, index)
                pos = en.getcoord(self.epanet_proj, index)
                elevation = en.getnodevalue(self.epanet_proj, index, en.ELEVATION)
                init_quality = en.getnodevalue(self.epanet_proj, index, en.INITQUAL)
                try:
                    source_quality = en.getnodevalue(self.epanet_proj, index, en.SOURCEQUAL)
                    source_pattern = en.getnodevalue(self.epanet_proj, index, en.SOURCEPAT)
                    source_type = en.getnodevalue(self.epanet_proj, index, en.SOURCETYPE)
                except:
                    source_quality = None
                    source_pattern = None
                    source_type = None
                self.model['coordinates'][index] = {}
                self.model['coordinates'][index]['x'] = pos[0]
                self.model['coordinates'][index]['y'] = pos[1]

                self.model['coordinates_lookup'][name] = {}
                self.model['coordinates_lookup'][name]['x'] = pos[0]
                self.model['coordinates_lookup'][name]['y'] = pos[1]


                self.model[node_types[type]][index] = {}
                self.model[node_types[type]][index]['name'] = name
                self.model[node_types[type]][index]['elevation'] = elevation
                self.model[node_types[type]][index]['init_quality'] = init_quality
                self.model[node_types[type]][index]['source_quality'] = source_quality
                self.model[node_types[type]][index]['source_pattern'] = source_pattern
                self.model[node_types[type]][index]['source_type'] = source_type

            # Get data that is specific to the component type
            for component in self.model:
                self.populate_component_data(component)

            return True

        except Exception as err:
            raise RuntimeError('Error loading model: {}'.format(err))


    def populate_junctions(self, type: str):
        for index in self.model[type]:
            base_demand = en.getnodevalue(self.epanet_proj, index, en.BASEDEMAND)
            demand_pattern = en.getnodevalue(self.epanet_proj, index, en.PATTERN)
            emitter = en.getnodevalue(self.epanet_proj, index, en.EMITTER)
            self.model[type][index]['base_demand'] = base_demand
            self.model[type][index]['demand_pattern'] = demand_pattern
            self.model[type][index]['emitter'] = emitter

    def populate_reservoirs(self, type: str):
        for index in self.model[type]:
            head = en.getnodevalue(self.epanet_proj, index, en.HEAD)
            self.model[type][index]['head'] = head

    def populate_tanks(self, type: str):
        for index in self.model[type]:
            init_volume = en.getnodevalue(self.epanet_proj, index, en.INITVOLUME)
            max_volume = en.getnodevalue(self.epanet_proj, index, en.MAXVOLUME)
            min_level = en.getnodevalue(self.epanet_proj, index, en.MINLEVEL)
            max_level = en.getnodevalue(self.epanet_proj, index, en.MAXLEVEL)
            diameter = en.getnodevalue(self.epanet_proj, index, en.TANKDIAM)
            min_volume = en.getnodevalue(self.epanet_proj, index, en.MINVOLUME)
            volume_curve_id = en.getnodevalue(self.epanet_proj, index, en.VOLCURVE)
            can_overflow = en.getnodevalue(self.epanet_proj, index, en.CANOVERFLOW)
            mix_model = en.getnodevalue(self.epanet_proj, index, en.MIXMODEL)
            mix_zone_volume = en.getnodevalue(self.epanet_proj, index, en.MIXZONEVOL)
            mix_fraction = en.getnodevalue(self.epanet_proj, index, en.MIXFRACTION)
            k_bulk = en.getnodevalue(self.epanet_proj, index, en.TANK_KBULK)
            self.model[type][index]['init_volume'] = init_volume
            self.model[type][index]['max_volume'] = max_volume
            self.model[type][index]['min_level'] = min_level
            self.model[type][index]['max_level'] = max_level
            self.model[type][index]['diameter'] = diameter
            self.model[type][index]['min_volume'] = min_volume
            self.model[type][index]['volume_curve_id'] = volume_curve_id
            self.model[type][index]['can_overflow'] = can_overflow
            self.model[type][index]['mix_model'] = mix_model
            self.model[type][index]['mix_zone_volume'] = mix_zone_volume
            self.model[type][index]['mix_fraction'] = mix_fraction
            self.model[type][index]['k_bulk'] = k_bulk

    def populate_pipes(self, type: str):
        for index in self.model[type]:
            length = en.getlinkvalue(self.epanet_proj, index, en.LENGTH)
            diameter = en.getlinkvalue(self.epanet_proj, index, en.DIAMETER)
            roughness = en.getlinkvalue(self.epanet_proj, index, en.DIAMETER)
            minor_loss_coeff = en.getlinkvalue(self.epanet_proj, index, en.DIAMETER)
            self.model[type][index]['length'] = length
            self.model[type][index]['diameter'] = diameter
            self.model[type][index]['roughness'] = roughness
            self.model[type][index]['minor_loss_coeff'] = minor_loss_coeff

    def populate_valves(self, type: str):
        for index in self.model[type]:
            length = en.getlinkvalue(self.epanet_proj, index, en.LENGTH)
            diameter = en.getlinkvalue(self.epanet_proj, index, en.DIAMETER)
            roughness = en.getlinkvalue(self.epanet_proj, index, en.DIAMETER)
            minor_loss_coeff = en.getlinkvalue(self.epanet_proj, index, en.DIAMETER)
            init_setting = en.getlinkvalue(self.epanet_proj, index, en.INITSETTING)
            self.model[type][index]['length'] = length
            self.model[type][index]['diameter'] = diameter
            self.model[type][index]['roughness'] = roughness
            self.model[type][index]['minor_loss_coeff'] = minor_loss_coeff
            self.model[type][index]['init_setting'] = init_setting

    def populate_pumps(self, type: str):
        for index in self.model[type]:
            init_setting = en.getlinkvalue(self.epanet_proj, index, en.INITSETTING)
            link_pattern = en.getlinkvalue(self.epanet_proj, index, en.LINKPATTERN)
            power_rating = en.getlinkvalue(self.epanet_proj, index, en.PUMP_POWER)
            h_curve_index = en.getlinkvalue(self.epanet_proj, index, en.PUMP_HCURVE)
            e_curve_index = en.getlinkvalue(self.epanet_proj, index, en.PUMP_ECURVE)
            e_cost = en.getlinkvalue(self.epanet_proj, index, en.PUMP_ECOST)
            e_pattern = en.getlinkvalue(self.epanet_proj, index, en.PUMP_EPAT)
            self.model[type][index]['init_setting'] = init_setting
            self.model[type][index]['link_pattern'] = link_pattern
            self.model[type][index]['power_rating'] = power_rating
            self.model[type][index]['h_curve_index'] = h_curve_index
            self.model[type][index]['e_curve_index'] = e_curve_index
            self.model[type][index]['e_cost'] = e_cost
            self.model[type][index]['e_pattern'] = e_pattern        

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

        self.hydraulic_node_dictionary = {}
        self.hydraulic_link_dictionary = {}
        self.quality_node_dictionary = {}

        while True:
            en.runH(ph=self.epanet_proj)
            time = en.gettimeparam(self.epanet_proj, en.HTIME)

            self.hydraulic_node_dictionary[time] = {}

            for i in range(count.Nodes):
                node_id = en.getnodeid(ph=self.epanet_proj, index=i + 1)
                pressure = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.PRESSURE)
                demand = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.DEMAND)
                demand_deficit = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.DEMANDDEFICIT)
                head = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.HEAD)
                tank_level = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.TANKLEVEL)
                tank_volume = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.TANKVOLUME)

                self.hydraulic_node_dictionary[time][node_id] = {}

                self.hydraulic_node_dictionary[time][node_id]['pressure'] = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.PRESSURE)
                self.hydraulic_node_dictionary[time][node_id]['demand'] = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.DEMAND)
                self.hydraulic_node_dictionary[time][node_id]['demand_deficit'] = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.DEMANDDEFICIT)
                self.hydraulic_node_dictionary[time][node_id]['head'] = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.HEAD)
                self.hydraulic_node_dictionary[time][node_id]['tank_level'] = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.TANKLEVEL)
                self.hydraulic_node_dictionary[time][node_id]['tank_volume'] = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.TANKVOLUME)

                self.simulationRange['pressure'].add(pressure)

                if False:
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

                self.hydraulic_link_dictionary[time] = {}
                self.hydraulic_link_dictionary[time][link_id] = {}
                self.hydraulic_link_dictionary[time][link_id]['status'] = en.getlinkvalue(ph=self.epanet_proj, index=i + 1, property=en.STATUS)
                self.hydraulic_link_dictionary[time][link_id]['velocity'] = en.getlinkvalue(ph=self.epanet_proj, index=i + 1, property=en.VELOCITY)
                self.hydraulic_link_dictionary[time][link_id]['flow'] = en.getlinkvalue(ph=self.epanet_proj, index=i + 1, property=en.FLOW)
                self.hydraulic_link_dictionary[time][link_id]['pump_state'] = en.getlinkvalue(ph=self.epanet_proj, index=i + 1, property=en.PUMP_STATE)

                if False:
                    hydraulic_links = hydraulic_links.append(
                        {'time': time,
                         'linkId': link_id,
                         'status': status,
                         'velocity': velocity,
                         'flow': flow,
                         'pumpState': pump_state},
                        ignore_index=True)
            t = en.nextH(ph=self.epanet_proj)

            ##print('H '+  str(t))
            if t <= 0:
                break
        en.closeH(ph=self.epanet_proj)

        # Run quality simulation
        en.openQ(ph=self.epanet_proj)
        en.initQ(ph=self.epanet_proj, saveFlag=0)
        while True:
            en.runQ(ph=self.epanet_proj)
            time = en.gettimeparam(self.epanet_proj, en.QTIME)

            self.quality_node_dictionary[time] = {}

            for i in range(count.Nodes):
                node_id = en.getnodeid(ph=self.epanet_proj, index=i + 1)
                quality = en.getnodevalue(ph=self.epanet_proj, index=i + 1, property=en.QUALITY)

                self.quality_node_dictionary[time][node_id] = {}
                self.quality_node_dictionary[time][node_id]['quality'] = quality

                self.simulationRange['quality'].add(quality)


                if False:
                    quality_nodes = quality_nodes.append(
                        {'time': time,
                         'nodeId': node_id,
                         'quality': quality},
                        ignore_index=True)

            t = en.nextQ(ph=self.epanet_proj)
            ##print('Q ' + str(t))
            if t <= 0:
                break
        en.closeQ(ph=self.epanet_proj)

        # Close project
        en.close(ph=self.epanet_proj)

        # Combine hydraulic and quality results

        hydraulic_nodes = pd.DataFrame.from_dict(self.hydraulic_node_dictionary, "index")
        hydraulic_links = pd.DataFrame.from_dict(self.hydraulic_link_dictionary, "index")
        quality_nodes = pd.DataFrame.from_dict(self.quality_node_dictionary, "index")

        result_nodes = pd.concat([hydraulic_nodes, quality_nodes], axis=1)
        result_nodes = result_nodes.loc[:, ~result_nodes.columns.duplicated()]

        self.simulationResult =  OutputsDynamic(result_nodes, hydraulic_links)
