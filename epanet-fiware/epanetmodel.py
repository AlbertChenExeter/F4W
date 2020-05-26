import epanet.toolkit as en
from typing import Optional, Union, List
from enum import Enum

import epanet_project_reader as epr
import epanet_project_writer as epw
from epanet_simulation import simulate_df, OutputsDynamic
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


class EPAnetModel:
    def __init__(self, network_name: str,
                 filename: Optional[str] = None,
                 output_path: Optional[str] = '.',
                 inp_coordinate_system: Optional[
                     nlw.CoordinateSystem] = nlw.CoordinateSystem.undefined,
                 gateway_server: Optional[str] = None,  # For existing model
                 client_id: Optional[str] = None,
                 client_secret: Optional[str] = None,
                 auth_url: Optional[str] = None):
        self.name = network_name
        self.inp_file = filename
        self.inp_coordinate_system = inp_coordinate_system
        self.gateway_server = gateway_server
        self.client_id = client_id
        self.client_secret = client_secret
        self.auth_url = auth_url
        self.rpt_file = '{}/{}.rpt'.format(output_path, self.name)
        self.out_file = '{}/{}.out'.format(output_path, self.name)
        self.model_source = enu.ModelSources.NoModel
        # Dictionaries containing network model data, generated from .inp file
        # if provided, else using FIWARE:
        self.model = None
        # EPANET projects
        self.proj_from_inp_model = None  # For testing
        self.proj_for_simulation = None
        # Simulation results
        self.result_from_inp_model = None   # For testing only
        self.result = None   # For visualisation and analysis
        # Status of simulation
        self.simulation_status_from_inp_model = SimStatus.none  # For testing
        self.simulation_status = SimStatus.none
        # Load model and generate EPANET project:
        self._load_model()  # Load from .inp file if available, else FIWARE
        self._populate_project()  # From .inp file if available, else FIWARE

    def _load_model(self):
        if self.inp_file:
            self.model = epr.get_model(self.inp_file, self.rpt_file)
            self.model_source = enu.ModelSources.Inp
        elif self.gateway_server:
            self.model = nlr.get_model(
                self.name, self.gateway_server, self.client_id,
                self.client_secret, self.auth_url)
            self.model_source = enu.ModelSources.Fiware
        else:
            raise RuntimeError(
                """ERROR: No model available to load. """
                """Please provide an .inp file or gateway server""")

    def _populate_project(self):
        proj_from_model = epw.populate_project(self.model, self.rpt_file)
        if self.model_source == enu.ModelSources.Inp:
            self.proj_from_inp_model = proj_from_model
            self.proj_for_simulation = en.createproject()
            en.open(
                ph=self.proj_for_simulation, inpFile=self.inp_file,
                rptFile=self.rpt_file, outFile='')
        else:
            self.proj_for_simulation = proj_from_model

# def _update_project(self, proj):
#     if self.model_source == enu.ModelSources.Fiware:
#         self.proj_from_inp_model = proj
#     elif self.model_source == enu.ModelSources.Inp:
#         self.proj_model_fiware = proj
#     else:
#         raise RuntimeError(
#             'ERROR: No model loaded. Load model using FIWARE or .inp file')

    def _update_project_status(self, status: SimStatus):
        if self.model_source == enu.ModelSources.Fiware:
            self.inp_proj_status = status
        elif self.model_source == enu.ModelSources.Inp:
            self.fiware_model_proj_status = status
        else:
            raise RuntimeError(
                'ERROR: No model loaded. Load model using FIWARE or .inp file')

    def get_node_ids(self, node_type: enu.NodeTypes) -> List[str]:
        components = self.model[node_type.name]
        return [components[component]['Name'] for component in components]

    def get_link_ids(self, link_type: enu.LinkTypes) -> List[str]:
        components = self.model[link_type.name]
        return [components[component]['Name'] for component in components]

    def set_link_property(
            self, link_id: str,
            prop: Union[
                enu.PipeProperties, enu.PumpProperties, enu.ValveProperties],
            value: float):
        self._check_valid_link_prop(link_id, prop)
        self._check_method_set(prop)
        identifier = prop.value.Identifier
        method = getattr(epw, prop.value.MethodSet)
        self.proj_for_simulation = method(
            self.proj_for_simulation, link_id, identifier, value)

    def set_node_property(
            self, node_id: str,
            prop: Union[enu.JunctionProperties, enu.ReservoirProperties,
                        enu.TankProperties], value: float):
        self._check_valid_node_prop(node_id, prop)
        self._check_method_set(prop)
        identifier = prop.value.Identifier
        method = getattr(epw, prop.value.MethodSet)
        self.proj_for_simulation = method(
            self.proj_for_simulation, node_id, identifier, value)

    def get_link_property(
            self, link_id: str, prop: Union[
                enu.PipeProperties, enu.PumpProperties, enu.ValveProperties]):
        self._check_valid_link_prop(link_id, prop)
        identifier = prop.value.Identifier
        method = getattr(epr, prop.value.MethodGet)
        return method(self.proj_for_simulation, link_id, identifier)

    def get_node_property(
            self, node_id: str,
            prop: Union[enu.JunctionProperties, enu.ReservoirProperties,
                        enu.TankProperties]):
        self._check_valid_node_prop(node_id, prop)
        identifier = prop.value.Identifier
        method = getattr(epr, prop.value.MethodGet)
        return method(self.proj_for_simulation, node_id, identifier)

    def set_time_param(self, param: enu.TimeParams, value: int):
        self._check_valid_time_param(param)
        self._check_method_set(param)
        identifier = param.value.Identifier
        method = getattr(en, param.value.MethodSet)
        method(self.proj_for_simulation, identifier, value)

    def get_time_param(self, param: enu.TimeParams):
        self._check_valid_time_param(param)
        identifier = param.value.Identifier
        method = getattr(en, param.value.MethodGet)
        return method(self.proj_for_simulation, identifier)

    def get_option(self, option: enu.Options):
        self._check_valid_option(option)
        identifier = option.value.Identifier
        method = getattr(epr, option.value.MethodGet, None)
        if not callable(method):
            method = getattr(en, option.value.MethodGet)
        return method(self.proj_for_simulation, identifier)

    def set_option(self, option: enu.Options, value: int):
        self._check_valid_option(option)
        self._check_method_set(option)
        identifier = option.value.Identifier
        method = getattr(epw, option.value.MethodSet, None)
        if callable(method):
            self.proj_for_simulation = method(
                self.proj_for_simulation, value)
        else:
            method = getattr(en, option.value.MethodSet)
            method(self.proj_for_simulation, identifier, value)

    def _get_node_type(self, node_id: str) -> enu.NodeTypes:
        for node_type in enu.NodeTypes:
            node_names = [
                self.model[node_type.name][key]['Name'] for key in self.model[
                    node_type.name]]
            if node_id in node_names:
                return node_type
        raise RuntimeError('ERROR: Node {} not found'.format(node_id))

    def _get_link_type(self, link_id: str) -> enu.LinkTypes:
        for link_type in enu.LinkTypes:
            link_names = [
                self.model[link_type.name][key]['Name'] for key in self.model[
                    link_type.name]]
            if link_id in link_names:
                return link_type
        raise RuntimeError('ERROR: Link {} not found'.format(link_id))

    def _check_valid_option(self, option: enu.Options):
        if option not in enu.Options:
            raise RuntimeError(
                'ERROR: {} is not a valid option'.format(
                    option))

    def _check_valid_time_param(self, param: enu.TimeParams):
        if param not in enu.TimeParams:
            raise RuntimeError(
                'ERROR: {} is not a valid time parameter'.format(
                    param))

    def _check_valid_link_prop(
            self, link_id: str,
            prop: Union[enu.PipeProperties, enu.PumpProperties,
                        enu.ValveProperties]) -> str:
        link_type = self._get_link_type(link_id)
        if any([
            (link_type.value <= 1) and (prop not in enu.PipeProperties),
            (link_type.value == 2) and (prop not in enu.PumpProperties),
            (link_type.value >= 3) and (prop not in enu.ValveProperties)
        ]):
            raise RuntimeError(
                'ERROR: {} is not a valid {} property'.format(
                    prop, link_type.name))
        return link_type.name

    def _check_valid_node_prop(
            self, node_id: str,
            prop: Union[enu.JunctionProperties, enu.ReservoirProperties,
                        enu.TankProperties]):
        node_type = self._get_node_type(node_id)
        if any([
            (node_type.value == 0) and (prop not in enu.JunctionProperties),
            (node_type.value == 1) and (prop not in enu.ReservoirProperties),
            (node_type.value == 2) and (prop not in enu.TankProperties)
        ]):
            raise RuntimeError(
                'ERROR: {} is not a valid {} property'.format(
                    prop, node_type.name))

    def _check_method_set(
            self,
            prop: Union[enu.PipeProperties, enu.PumpProperties,
                        enu.ValveProperties, enu.JunctionProperties,
                        enu.ReservoirProperties, enu.TankProperties,
                        enu.TimeParams, enu.Options]):
        if prop.value.MethodSet is None:
            raise RuntimeError(
                'ERROR: {} cannot be set (read only)'.format(prop))

    def simulate_init(self):
        [self.proj_for_simulation, self.component_count,
         self.result
         ] = es.initialise_simulation(self.proj_for_simulation)
        self.simulation_status = SimStatus.initialised

    def simulate_step(self, clear_previous_data=False):
        # Run a single simulation step
        if self.simulation_status == SimStatus.none:
            raise RuntimeError('Error: Simulation not initialised. '
                               'Use simulate_init()')
        if self.simulation_status in [SimStatus.finished, SimStatus.closed]:
            raise RuntimeError('Error: Simulation already finished '
                               'and/or closed')
        # delete existing simulation data to stop memory consumption
        if clear_previous_data is True:
            self.result = OutputsDynamic(
                HydraulicNodes={},
                HydraulicLinks={},
                QualityNodes={},
                QualityLinks={},
                Ranges=self.result.Ranges
            )
        [self.proj_for_simulation, self.proj_t, self.result
         ] = es.simulate_step(
            self.proj_for_simulation,
            self.component_count,
            self.result
        )
        if self.proj_t <= 0:
            self.simulation_status = SimStatus.finished
            self.simulate_close()
        else:
            self.simulation_status = SimStatus.started

    # def set_node_value(
    #         self, node_id: str,
    #         prop: Union[enu.JunctionProperties, enu.ReservoirProperties,
    #                     enu.TankProperties]):
    #     proj = proj_for_simulation

    #     self._update_project(proj)

    def simulate_close(self):
        # Close hydraulic and quality simulation
        if self.simulation_status in [SimStatus.none, SimStatus.closed]:
            raise RuntimeError('Error: No simulation to close')
        self.proj_for_simulation = es.finish_simulation(
            self.proj_for_simulation)
        self.simulation_status = SimStatus.closed

    def simulate_full(self):
        # Run full simulation (non step-by-step).
        # simulate_init() and simulate_close() not required before/after.
        if self.proj_for_simulation is None:
            raise RuntimeError('Error: No project loaded for simulation')
        self.result = simulate_df(self.proj_for_simulation)

    def simulate_full_from_inp_model(self) -> OutputsDynamic:
        # For testing only (simulate from inp directly otherwise)
        if self.proj_from_inp_model is None:
            raise RuntimeError('Error: No .inp file loaded for simulation')
        self.result_from_inp_model = simulate_df(self.proj_from_inp_model)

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
            options = self.model['Options']
            coordinate_system = self.inp_coordinate_system
            network_name = self.name
            data_all_components = []
            for index in self.model[component_type]:
                data = self.model[component_type][index]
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
        if self.model_source != enu.ModelSources.Inp:
            raise RuntimeError(
                'ERROR: No .inp file available to post')
        access_token = fc.get_access_token(client_id, client_secret, auth_url)
        fc.delete_network(access_token, gateway_server, self.name)
        for component in self.model:
            self._post_components(access_token, component, gateway_server)
