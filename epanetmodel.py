import epanet.toolkit as en
from typing import Union, Optional

import epanet_project_reader as epr
from epanet_simulation import simulate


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
    def __init__(self, network_name: str,
                 filename: Optional[str] = None,
                 output_path: Optional[str] = '.'):
        self.name = network_name
        self.inp_file = filename
        self.rpt_file = '{}/{}.rpt'.format(output_path, self.name)
        self.model = {}
        self.simulationResult = None
        if filename:
            self._load_model_from_inp()

    def to_string(self):
        result = ''
        for key in self.model:
            result += key + ':' + str(len(self.model[key]))
            result += '\n'
        return result

    def _load_model_from_inp(self):
        epanet_proj = en.createproject()
        self.model = {}
        try:
            en.open(ph=epanet_proj, inpFile=self.inp_file,
                    rptFile=self.rpt_file, outFile='')
            count = epr.get_component_count(epanet_proj)

            # Initialise dictionaries
            for key in link_types:
                self.model[link_types[key]] = {}
            for key in node_types:
                self.model[node_types[key]] = {}
            self.model['coordinates'] = {}

            # Initialise individual links
            for index in range(1, count.Links + 1):
                type = en.getlinktype(epanet_proj, index)
                self.model[link_types[type]][index] = None

            # Initialise individual nodes and coordinates
            for index in range(1, count.Nodes+1):
                type = en.getnodetype(epanet_proj, index)
                self.model[node_types[type]][index] = None
                self.model['coordinates'][index] = {}

            # Get data for every link and node
            for component in self.model:
                self._populate_component_data(epanet_proj, component)

            en.close(ph=epanet_proj)
            return True

        except Exception as err:
            raise RuntimeError('Error loading model: {}'.format(err))

    def _populate_coordinates(self, index: int, data: Union[
            epr.NodeJunctionData, epr.NodeReservoirData, epr.NodeTankData]):
        self.model['coordinates'][index]['x'] = data.Position[0]
        self.model['coordinates'][index]['y'] = data.Position[1]

    def _populate_junctions(self, epanet_proj, type: str):
        for index in self.model[type]:
            data = epr.get_node_junction_data(epanet_proj, index)
            self.model[type][index] = data
            self._populate_coordinates(index, data)

    def _populate_reservoirs(self, epanet_proj, type: str):
        for index in self.model[type]:
            data = epr.get_node_reservoir_data(epanet_proj, index)
            self.model[type][index] = data
            self._populate_coordinates(index, data)

    def _populate_tanks(self, epanet_proj, type: str):
        for index in self.model[type]:
            data = epr.get_node_tank_data(epanet_proj, index)
            self.model[type][index] = data
            self._populate_coordinates(index, data)

    def _populate_pipes(self, epanet_proj, type: str):
        for index in self.model[type]:
            data = epr.get_link_pipe_data(epanet_proj, index)
            self.model[type][index] = data

    def _populate_valves(self, epanet_proj, type: str):
        for index in self.model[type]:
            data = epr.get_link_valve_data(epanet_proj, index)
            self.model[type][index] = data

    def _populate_pumps(self, epanet_proj, type: str):
        for index in self.model[type]:
            data = epr.get_link_pump_data(epanet_proj, index)
            self.model[type][index] = data

    def _populate_component_data(self, epanet_proj, type: str):
        method_names = {
            'Junction': '_populate_junctions',
            'Reservoir': '_populate_reservoirs',
            'Tank': '_populate_tanks',
            'CheckValvePipe': '_populate_valves',
            'Pipe': '_populate_pipes',
            'Pump': '_populate_pumps',
            'PRValve': '_populate_valves',
            'PSValve': '_populate_valves',
            'PBValve': '_populate_valves',
            'FCValve': '_populate_valves',
            'TCValve': '_populate_valves',
            'GPValve': '_populate_valves'
        }
        method_name = method_names.get(type)
        if method_name:
            method = getattr(self, method_name)
            return method(epanet_proj, type)

    def simulate_from_inp(self):
        try:
            epanet_proj = en.createproject()
            en.open(ph=epanet_proj, inpFile=self.inp_file,
                    rptFile=self.rpt_file, outFile='')
            self.simulationResult = simulate(epanet_proj)
            en.close(ph=epanet_proj)
        except Exception as err:
            raise RuntimeError(
                'Error running simulation from .inp file: {}'.format(err))

