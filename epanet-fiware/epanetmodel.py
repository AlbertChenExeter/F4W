import epanet.toolkit as en
from typing import Optional, Union, List
from enum import Enum

import epanet_project_reader as epr
import epanet_project_writer as epw
from epanet_simulation import simulate_df, simulate_rpt, OutputsDynamic
import epanet_simulation as es
import fiware_connection as fc
import ngsi_ld_writer as nlw
import ngsi_ld_reader as nlr
import enumerations as enu


class SimStatus(Enum):
    none = 'none'
    initialised = 'initialised'
    started = 'started'
    finished = 'finished'
    closed = 'closed'


def _check_enum(prop, expected_enum):
    if prop not in expected_enum:
        raise RuntimeError(
            'Error: Property {} invalid. Property in {} expected.'.format(
                prop, expected_enum))


class EPAnetModel:
    def __init__(self, network_name: str,
                 filename: Optional[str] = None,
                 output_path: Optional[str] = '.',
                 inp_coordinate_system: Optional[
                     nlw.CoordinateSystem] = nlw.CoordinateSystem.undefined):
        self.name = network_name
        self.inp_file = filename
        self.inp_coordinate_system = inp_coordinate_system
        self.rpt_file = '{}/{}.rpt'.format(output_path, self.name)
        self.out_file = '{}/{}.out'.format(output_path, self.name)
        # Dictionary containing network data from EPANET inp file:
        self.epanet_model = None
        # Dictionary containing network data from FIWARE:
        self.fiware_model = None
        # EPANET project generated from EPANET inp file:
        self.inp_proj = None
        # EPANET project generated from self.epanet_model:
        self.epanet_model_proj = None
        # EPANET project generated from self.fiware_model:
        self.fiware_model_proj = None
        # Simulation results from self.inp_proj:
        self.inp_proj_result = None
        # Simulation results from self.epanet_model_proj:
        self.epanet_model_proj_result = None
        # Simulation results from self.fiware_model_proj
        self.fiware_model_proj_result = None
        self.inp_proj_status = SimStatus.none
        self.inp_proj_hyd_results = {}
        self.inp_proj_qual_status = SimStatus.none
        if filename:
            self._load_model_from_inp()

    def _select_model(self):
        if self.fiware_model:
            return self.fiware_model
        elif self.epanet_model:
            return self.epanet_model
        else:
            raise RuntimeError(
                'ERROR: No model loaded. Load model using FIWARE or .inp file')

    def get_node_ids(self, node_type: enu.NodeTypes) -> List[str]:
        model = self._select_model()
        components = model[node_type.name]
        return [components[component]['Name'] for component in components]

    def get_link_ids(self, link_type: enu.LinkTypes) -> List[str]:
        model = self._select_model()
        components = model[link_type.name]
        return [components[component]['Name'] for component in components]

    def get_pipe_property(
            self, link_id: str, prop: enu.PipeProperties):
        link_type = self._check_link_type(link_id, [
            enu.LinkTypes.Pipe, enu.LinkTypes.CheckValvePipe])
        _check_enum(prop, enu.PipeProperties)
        return self._get_link_property(link_type, link_id, prop)

    def get_pump_property(
            self, link_id: str, prop: enu.PumpProperties):
        link_type = self._check_link_type(link_id, [enu.LinkTypes.Pump])
        _check_enum(prop, enu.PumpProperties)
        return self._get_link_property(link_type, link_id, prop)

    def get_valve_property(
            self, link_id: str, prop: enu.ValveProperties):
        link_type = self._check_link_type(link_id, [
            enu.LinkTypes.PRValve, enu.LinkTypes.PSValve,
            enu.LinkTypes.PBValve, enu.LinkTypes.FCValve,
            enu.LinkTypes.TCValve, enu.LinkTypes.GPValve])
        _check_enum(prop, enu.ValveProperties)
        return self._get_link_property(link_type, link_id, prop)

    def get_junction_property(
            self, node_id: str, prop: enu.JunctionProperties):
        node_type = self._check_node_type(node_id, [enu.NodeTypes.Junction])
        _check_enum(prop, enu.JunctionProperties)
        return self._get_link_property(node_type, node_id, prop)

    def get_reservoir_property(
            self, node_id: str, prop: enu.ReservoirProperties):
        node_type = self._check_node_type(node_id, [enu.NodeTypes.Reservoir])
        _check_enum(prop, enu.ReservoirProperties)
        return self._get_link_property(node_type, node_id, prop)

    def get_tank_property(
            self, node_id: str, prop: enu.TankProperties):
        node_type = self._check_node_type(node_id, [enu.NodeTypes.Tank])
        _check_enum(prop, enu.TankProperties)
        return self._get_link_property(node_type, node_id, prop)

    def _check_node_type(
            self, node_id: str, allowable_types: List[enu.NodeTypes]):
        node_type = self._get_node_type(node_id)
        if node_type not in allowable_types:
            raise RuntimeError(
                """ERROR: Node {} is not not the expected type. """
                """Should be in {}""".format(node_id, allowable_types))
        return node_type

    def _check_link_type(
            self, link_id: str, allowable_types: List[enu.LinkTypes]):
        link_type = self._get_link_type(link_id)
        if link_type not in allowable_types:
            raise RuntimeError(
                """ERROR: Link {} is not not the expected type. """
                """Should be in {}""".format(link_id, allowable_types))
        return link_type

    def _get_node_type(self, node_id: str) -> enu.NodeTypes:
        model = self._select_model()
        for node_type in enu.NodeTypes:
            node_names = [
                model[node_type.name][key]['Name'] for key in model[
                    node_type.name]]
            if node_id in node_names:
                return node_type
        raise RuntimeError('ERROR: Node {} not found'.format(node_id))

    def _get_link_type(self, link_id: str) -> enu.LinkTypes:
        model = self._select_model()
        for link_type in enu.LinkTypes:
            link_names = [
                model[link_type.name][key]['Name'] for key in model[
                    link_type.name]]
            if link_id in link_names:
                return link_type
        raise RuntimeError('ERROR: Link {} not found'.format(link_id))

    def _get_link_property(
            self, link_type: enu.LinkTypes, link_id: str,
            prop: Union[
                enu.PipeProperties, enu.PumpProperties, enu.ValveProperties]):
        model = self._select_model()
        for link in model[link_type.name]:
            name = model[link_type.name][link]['Name']
            if name == link_id:
                return model[link_type.name][link][prop.value]
        raise RuntimeError('Error getting link property')

    def _get_node_property(
            self, node_type: enu.NodeTypes, node_id: str,
            prop: Union[enu.JunctionProperties, enu.ReservoirProperties,
                        enu.TankProperties]):
        model = self._select_model()
        for link in model[node_type.name]:
            name = model[node_type.name][link]['Name']
            if name == node_id:
                return model[node_type.name][link][prop.value]
        raise RuntimeError('Error getting node property')

    def to_string(self):
        result = ''
        for key in self.epanet_model:
            result += key + ':' + str(len(self.epanet_model[key]))
            result += '\n'
        return result

    def _load_model_from_inp(self):
        self.epanet_model = epr.empty_model_dict()
        self.inp_proj = en.createproject()

        # try:
        en.open(ph=self.inp_proj, inpFile=self.inp_file,
                rptFile=self.rpt_file, outFile='')
        count = epr.get_component_count(self.inp_proj)

        # Initialise individual links
        for index in range(1, count.Links + 1):
            component_type = en.getlinktype(self.inp_proj, index)
            self.epanet_model[enu.LinkTypes(component_type).name][index] = None

        # Initialise individual nodes and coordinates
        for index in range(1, count.Nodes+1):
            component_type = en.getnodetype(self.inp_proj, index)
            self.epanet_model[enu.NodeTypes(component_type).name][index] = None
            self.epanet_model['coordinates'][index] = {}

        # Initialise patterns
        for index in range(1, count.Patterns+1):
            self.epanet_model['Pattern'][index] = None

        # Initialise curves
        for index in range(1, count.Curves+1):
            self.epanet_model['Curve'][index] = None

        # Get data for every component
        for component in self.epanet_model:
            self._populate_component_data(component)

        return True

        # except Exception as err:
        #     raise RuntimeError('Error loading model: {}'.format(err))

    def _populate_coordinates(self, index: int, data: dict):
        self.epanet_model['coordinates'][index]['x'] = data['Position'][0]
        self.epanet_model['coordinates'][index]['y'] = data['Position'][1]

    def _populate_junctions(self, component_type: str):
        for index in self.epanet_model[component_type]:
            data = epr.get_node_junction_data(self.inp_proj, index)
            self.epanet_model[component_type][index] = data
            self._populate_coordinates(index, data)

    def _populate_reservoirs(self, component_type: str):
        for index in self.epanet_model[component_type]:
            data = epr.get_node_reservoir_data(self.inp_proj, index)
            self.epanet_model[component_type][index] = data
            self._populate_coordinates(index, data)

    def _populate_tanks(self, component_type: str):
        for index in self.epanet_model[component_type]:
            data = epr.get_node_tank_data(self.inp_proj, index)
            self.epanet_model[component_type][index] = data
            self._populate_coordinates(index, data)

    def _populate_pipes(self, component_type: str):
        for index in self.epanet_model[component_type]:
            data = epr.get_link_pipe_data(self.inp_proj, index)
            self.epanet_model[component_type][index] = data

    def _populate_valves(self, component_type: str):
        for index in self.epanet_model[component_type]:
            data = epr.get_link_valve_data(self.inp_proj, index)
            self.epanet_model[component_type][index] = data

    def _populate_pumps(self, component_type: str):
        for index in self.epanet_model[component_type]:
            data = epr.get_link_pump_data(self.inp_proj, index)
            self.epanet_model[component_type][index] = data

    def _populate_patterns(self, component_type: str):
        for index in self.epanet_model[component_type]:
            data = epr.get_pattern_data(self.inp_proj, index)
            self.epanet_model[component_type][index] = data

    def _populate_curves(self, component_type: str):
        for index in self.epanet_model[component_type]:
            data = epr.get_curve_data(self.inp_proj, index)
            self.epanet_model[component_type][index] = data

    def _populate_controls(self, component_type: str):
        for index in self.epanet_model[component_type]:
            data = epr.get_control_data(self.inp_proj, index)
            self.epanet_model[component_type][index] = data

    # def _populate_rules(self, component_type: str):
    #     for index in self.epanet_model[component_type]:
    #         data = epr.get_rule_data(self.inp_proj, index)
    #         self.epanet_model[component_type][index] = data

    def _populate_options(self, component_type: str):
        data = epr.get_options(self.inp_proj)
        self.epanet_model[component_type] = data

    def _populate_times(self, component_type: str):
        data = epr.get_times(self.inp_proj)
        self.epanet_model[component_type] = data

    def _populate_component_data(self, component_type: str):
        method_names = {
            'Times': '_populate_times',
            'Options': '_populate_options',
            'Junction': '_populate_junctions',
            'Reservoir': '_populate_reservoirs',
            'Tank': '_populate_tanks',
            'CheckValvePipe': '_populate_pipes',
            'Pipe': '_populate_pipes',
            'Pump': '_populate_pumps',
            'PRValve': '_populate_valves',
            'PSValve': '_populate_valves',
            'PBValve': '_populate_valves',
            'FCValve': '_populate_valves',
            'TCValve': '_populate_valves',
            'GPValve': '_populate_valves',
            'Pattern': '_populate_patterns',
            'Curve': '_populate_curves',
            'Control': '_populate_controls',
            # 'Rule': '_populate_rules'
        }
        method_name = method_names.get(component_type)
        if method_name:
            method = getattr(self, method_name)
            return method(component_type)

    def init_from_inp(self):
        if self.inp_proj is None:
            raise RuntimeError('Error: No .inp to initialise')
        [self.inp_proj, self.inp_proj_count,
         self.inp_proj_result
         ] = es.initialise_simulation(self.inp_proj)
        self.inp_proj_status = SimStatus.initialised

    def close_from_inp(self):
        if self.inp_proj_status in [SimStatus.none, SimStatus.closed]:
            raise RuntimeError('Error: No simulation to close')
        self.inp_proj = es.finish_simulation(self.inp_proj)
        self.inp_proj_status = SimStatus.closed

    def simulate_step_from_inp(self, clear_previous_data=False):
        if self.inp_proj_status == SimStatus.none:
            raise RuntimeError('Error: Simulation not initialised. '
                               'Use init_from_inp()')
        if self.inp_proj_status in [SimStatus.finished, SimStatus.closed]:
            raise RuntimeError('Error: Simulation already finished '
                               'and/or closed')

        # delete existing simulation data to stop memory consumption
        if clear_previous_data is True:
            self.inp_proj_result = OutputsDynamic(
                HydraulicNodes={},
                HydraulicLinks={},
                QualityNodes={},
                QualityLinks={},
                Ranges=self.inp_proj_result.Ranges
            )

        [self.inp_proj, self.inp_proj_t, self.inp_proj_result
         ] = es.simulate_step(
            self.inp_proj,
            self.inp_proj_count,
            self.inp_proj_result
        )
        if self.inp_proj_t <= 0:
            self.inp_proj_status = SimStatus.finished
        else:
            self.inp_proj_status = SimStatus.started

    def simulate_from_inp(self, df_flag: Optional[bool] = True):
        if self.inp_proj is None:
            raise RuntimeError('Error: No .inp to simulate')
        try:
            en.open(ph=self.inp_proj, inpFile=self.inp_file,
                    rptFile=self.rpt_file, outFile=self.out_file)
            if df_flag:
                self.inp_proj_result = simulate_df(self.inp_proj)
            else:
                self.inp_proj_result = simulate_rpt(self.inp_proj)
        except Exception as err:
            raise RuntimeError(
                'Error running simulation from .inp file: {}'.format(err))

    def simulate_from_generated_model_from_inp(self) -> OutputsDynamic:
        if self.epanet_model_proj is None:
            raise RuntimeError(
                'Error: No model loaded. Use populate_project() before '
                'attempting simulation')
        self.epanet_model_proj_result = simulate_df(self.epanet_model_proj)

    def populate_project_from_inp(self):
        if self.epanet_model is None:
            raise RuntimeError(
                'Error: No model generated. Load model from .inp file or '
                'FIWARE before attempting to generate a project')
        self.epanet_model_proj = epw.populate_project(
            self.epanet_model, self.rpt_file)

    def _post_components(self, access_token: Union[str, None],
                         component_type: str, gateway_server: str):
        method_names = {
            # 'Times': '_post_times',
            # 'Options': '_post_options',
            'Junction': 'json_ld_junction',
            'Reservoir': 'json_ld_reservoir',
            'Tank': 'json_ld_tank',
            'CheckValvePipe': 'json_ld_pipe',
            'Pipe': 'json_ld_pipe',
            'Pump': 'json_ld_pump',
            'PRValve': 'json_ld_valve',
            'PSValve': 'json_ld_valve',
            'PBValve': 'json_ld_valve',
            'FCValve': 'json_ld_valve',
            'TCValve': 'json_ld_valve',
            'GPValve': 'json_ld_valve',
            'Pattern': 'json_ld_pattern',
            'Curve': 'json_ld_curve'
        }
        method_name = method_names.get(component_type)
        if method_name:
            print('Posting {}s'.format(component_type))
            method = getattr(nlw, method_name)
            options = self.epanet_model['Options']
            coordinate_system = self.inp_coordinate_system
            network_name = self.name
            data_all_components = []
            for index in self.epanet_model[component_type]:
                data = self.epanet_model[component_type][index]
                data_model_dict = method(data, options, coordinate_system)
                if data_model_dict:
                    data_all_components.append(data_model_dict)
            if len(data_all_components) > 0:
                fc.create_entities(access_token, data_all_components,
                                   gateway_server, network_name)

    def post_network_model(self,
                           gateway_server: str,
                           client_id: Optional[str] = None,
                           client_secret: Optional[str] = None,
                           auth_url: Optional[str] = None):
        if self.epanet_model is None:
            raise RuntimeError(
                'Error: No model available to post. Load model from .inp file '
                'before attempting to generate and post entities')
        access_token = fc.get_access_token(client_id, client_secret, auth_url)
        fc.delete_network(access_token, gateway_server, self.name)
        for component in self.epanet_model:
            self._post_components(access_token, component, gateway_server)

    def populate_project_from_fiware(self,
                                     gateway_server: str,
                                     client_id: Optional[str] = None,
                                     client_secret: Optional[str] = None,
                                     auth_url: Optional[str] = None):
        self.fiware_model = nlr.model_from_fiware(
            client_id, client_secret, auth_url, gateway_server, self.name)
        # Provide some times (need to update)
        self.fiware_model['Times'] = {
            'Duration': 86400,
            'HydraulicStep': 3600,
            'QualityStep': 300,
            'PatternStart': 0,
            'ReportStep': 3600,
            'ReportStart': 0,
            'RuleStep': 360,
            'Statistic': 0,
            'StartTime': 0,
        }

        self.fiware_model_proj = epw.populate_project(
            self.fiware_model, self.rpt_file)

    def simulate_from_generated_model_from_fiware(self) -> OutputsDynamic:
        if self.fiware_model_proj is None:
            raise RuntimeError(
                'Error: No model loaded. Use populate_project_from_fiware() '
                'before attempting simulation')
        self.fiware_model_proj_result = simulate_df(self.fiware_model_proj)
