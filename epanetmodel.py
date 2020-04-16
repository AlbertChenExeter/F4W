import epanet.toolkit as en
from typing import Optional
from enum import Enum

import epanet_project_reader as epr
import epanet_project_writer as epw
from epanet_simulation import simulate_df, simulate_rpt, OutputsDynamic
import epanet_simulation as es
import fiware_connection as fc
import ngsi_ld_writer as nlw
import ngsi_ld_reader as nlr


class SimStatus(Enum):
    none = 'none'
    initialised = 'initialised'
    started = 'started'
    finished = 'finished'
    closed = 'closed'


class EPAnetModel:
    def __init__(self, network_name: str,
                 filename: Optional[str] = None,
                 output_path: Optional[str] = '.'):
        self.name = network_name
        self.inp_file = filename
        self.rpt_file = '{}/{}.rpt'.format(output_path, self.name)
        self.out_file = '{}/{}.out'.format(output_path, self.name)
        self.epanet_model = None    # Dictionary containing network data from EPANET inp file
        self.fiware_model = None    # Dictionary containing network data from FIWARE
        self.inp_proj = None            # EPANET project generated from EPANET inp file
        self.epanet_model_proj = None   # EPANET project generated from self.epanet_model
        self.fiware_model_proj = None   # EPANET project generated from self.fiware_model
        self.inp_proj_result = None             # Simulation results from self.inp_proj
        self.epanet_model_proj_result = None    # Simulation results from self.epanet_model_proj
        self.fiware_model_proj_result = None    # Simulation results from self.fiware_model_proj
        self.inp_proj_hyd_status = SimStatus.none
        self.inp_proj_hyd_results = {}
        self.inp_proj_qual_status = SimStatus.none
        if filename:
            self._load_model_from_inp()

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
            self.epanet_model[epr.LINK_TYPES[component_type]][index] = None

        # Initialise individual nodes and coordinates
        for index in range(1, count.Nodes+1):
            component_type = en.getnodetype(self.inp_proj, index)
            self.epanet_model[epr.NODE_TYPES[component_type]][index] = None
            self.epanet_model['coordinates'][index] = {}

        # Initialise patterns
        for index in range(1, count.Patterns+1):
            self.epanet_model['Pattern'][index] = None

        # Initialise curves
        for index in range(1, count.Curves+1):
            self.epanet_model['Curve'][index] = None

        # Initialise controls
        for index in range(1, count.Controls+1):
            self.epanet_model['Control'][index] = None

        # # Initialise rules
        # for index in range(1, count.Rules+1):
        #     self.epanet_model['Rule'][index] = None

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

    def init_hyd_from_inp(self):
        if self.inp_proj is None:
            raise RuntimeError('Error: No .inp to initialise')
        [self.inp_proj,
         self.inp_proj_count,
         hydraulic_node_dict,
         hydraulic_link_dict,
         simulation_ranges
         ] = es.initialise_hyd_simulation(self.inp_proj)
        self.inp_proj_hyd_status = SimStatus.initialised
        self.inp_proj_result = OutputsDynamic(
            hydraulic_node_dict, {}, hydraulic_link_dict, {},
            simulation_ranges)

    def close_hyd_from_inp(self):
        if self.inp_proj_hyd_status in [SimStatus.none, SimStatus.closed]:
            raise RuntimeError('Error: No hydraulic simulation to close')
        self.inp_proj = es.finish_hyd_simulation(self.inp_proj)
        self.inp_proj_hyd_status = SimStatus.closed

    def simulate_hyd_step_from_inp(self, clear_previous_data=False):
        if self.inp_proj_hyd_status == SimStatus.none:
            raise RuntimeError('Error: Hydraulic simulation not initialised. '
                               'Use init_hyd_from_inp()')
        if self.inp_proj_hyd_status in [SimStatus.finished, SimStatus.closed]:
            raise RuntimeError('Error: Hydraulic simulation already finished '
                               'and/or closed')

        ##delete existing simulation data to stop memory consumption
        if clear_previous_data is True:
                self.inp_proj_result = OutputsDynamic(
                    HydraulicNodes={},
                    HydraulicLinks={},
                    QualityNodes={}, QualityLinks={}, Ranges=self.inp_proj_result.Ranges
                )

        [self.inp_proj,
         self.inp_proj_t,
         hydraulic_node_dict,
         hydraulic_link_dict,
         simulation_ranges
         ] = es.simulate_hyd_step(
            self.inp_proj,
            self.inp_proj_count,
            self.inp_proj_result.HydraulicNodes,
            self.inp_proj_result.HydraulicLinks,
            self.inp_proj_result.Ranges
        )
        self.inp_proj_result = OutputsDynamic(
            HydraulicNodes=hydraulic_node_dict,
            HydraulicLinks=hydraulic_link_dict,
            QualityNodes={}, QualityLinks={}, Ranges=simulation_ranges
        )
        if self.inp_proj_t <= 0:
            self.inp_proj_hyd_status = SimStatus.finished
        else:
            self.inp_proj_hyd_status = SimStatus.started

    def simulate_from_inp(self, df_flag: bool):
        if self.inp_proj is None:
            raise RuntimeError('Error: No .inp to simulate')

        if False:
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
        else:
            en.open(ph=self.inp_proj, inpFile=self.inp_file,
                    rptFile=self.rpt_file, outFile=self.out_file)
            if df_flag:
                self.inp_proj_result = simulate_df(self.inp_proj)
            else:
                self.inp_proj_result = simulate_rpt(self.inp_proj)

    def simulate_from_generated_model(self) -> OutputsDynamic:
        if self.epanet_model_proj is None:
            raise RuntimeError(
                'Error: No model loaded. Use populate_project() before '
                'attempting simulation')
        self.epanet_model_proj_result = simulate_df(self.epanet_model_proj)

    def populate_project(self):
        if self.epanet_model is None:
            raise RuntimeError(
                'Error: No model generated. Load model from .inp file or '
                'FIWARE before attempting to generate a project')
        units_type = int(self.epanet_model['Options'].FlowUnits)
        head_loss_type = int(self.epanet_model['Options'].HeadLossFormula)
        self.epanet_model_proj = en.createproject()
        en.init(ph=self.epanet_model_proj,
                rptFile=self.rpt_file, outFile='',
                unitsType=units_type, headLossType=head_loss_type)
        for component in self.epanet_model:
            self._generate_components(component)

    def _generate_components(self, component_type: str):
        # try:
        method_names = {
            'Times': '_set_times',
            'Options': '_set_options',
            'Junction': '_generate_junctions',
            'Reservoir': '_generate_reservoirs',
            'Tank': '_generate_tanks',
            'CheckValvePipe': '_generate_pipes',
            'Pipe': '_generate_pipes',
            'Pump': '_generate_pumps',
            'PRValve': '_generate_valves',
            'PSValve': '_generate_valves',
            'PBValve': '_generate_valves',
            'FCValve': '_generate_valves',
            'TCValve': '_generate_valves',
            'GPValve': '_generate_valves',
            'Pattern': '_generate_patterns',
            'Curve': '_generate_curves'
        }
        method_name = method_names.get(component_type)
        if method_name:
            method = getattr(self, method_name)
            return method(component_type)
        # except Exception as err:
        #     raise RuntimeError(
        #         'Error populating project from dictionaries: {}'.format(err))

    def _set_times(self, component_type: str):
        data = self.epanet_model[component_type]
        self.epanet_model_proj = epw.set_times(
            self.epanet_model_proj, data
        )

    def _set_options(self, component_type: str):
        data = self.epanet_model[component_type]
        junctions = self.epanet_model['Junction']
        tanks = self.epanet_model['Tank']
        reservoirs = self.epanet_model['Reservoir']
        self.epanet_model_proj = epw.set_options(
            self.epanet_model_proj, data, junctions, tanks, reservoirs
        )

    def _generate_curves(self, component_type: str):
        for index in self.epanet_model[component_type]:
            data = self.epanet_model[component_type][index]
            en.addcurve(
                ph=self.epanet_model_proj,
                id=data['Name']
            )
            index_new = en.getcurveindex(
                ph=self.epanet_model_proj,
                id=data['Name']
            )
            self.epanet_model[component_type][index]['IndexNew'] = index_new
            en.setcurve(
                ph=self.epanet_model_proj,
                index=index_new,
                xValues=epw.make_array(data['XValues']),
                yValues=epw.make_array(data['YValues']),
                nPoints=data['Length']
            )

    def _generate_patterns(self, component_type: str):
        for index in self.epanet_model[component_type]:
            data = self.epanet_model[component_type][index]
            en.addpattern(
                ph=self.epanet_model_proj,
                id=data['Name']
            )
            index_new = en.getpatternindex(
                ph=self.epanet_model_proj,
                id=data['Name']
            )
            self.epanet_model[component_type][index]['IndexNew'] = index_new
            en.setpattern(
                ph=self.epanet_model_proj,
                index=index_new,
                values=epw.make_array(data['Values']),
                len=data['Length']
            )

    def _create_links(self, component_type: str):
        type_index = epr.LINK_TYPES_REV[component_type]
        for index in self.epanet_model[component_type]:
            data = self.epanet_model[component_type][index]
            en.addlink(
                ph=self.epanet_model_proj,
                id=data['Name'],
                linkType=type_index,
                fromNode=data['StartNodeID'],
                toNode=data['EndNodeID']
            )
            index_new = en.getlinkindex(self.epanet_model_proj, data['Name'])
            self.epanet_model[component_type][index]['IndexNew'] = index_new
            self.epanet_model_proj = epw.add_link_data(
                self.epanet_model_proj,
                self.epanet_model[component_type][index]
            )

    def _generate_pipes(self, component_type: str):
        self._create_links(component_type)
        for index in self.epanet_model[component_type]:
            data = self.epanet_model[component_type][index]
            self.epanet_model_proj = epw.add_pipe_data(
                self.epanet_model_proj, data
            )

    def _generate_valves(self, component_type: str):
        self._create_links(component_type)
        for index in self.epanet_model[component_type]:
            data = self.epanet_model[component_type][index]
            self.epanet_model_proj = epw.add_valve_data(
                self.epanet_model_proj, data
            )

    def _generate_pumps(self, component_type: str):
        self._create_links(component_type)
        for index in self.epanet_model[component_type]:
            data = self.epanet_model[component_type][index]
            curves = self.epanet_model['Curve']
            self.epanet_model_proj = epw.add_pump_data(
                self.epanet_model_proj, data, curves
            )

    def _create_nodes(self, component_type: str):
        type_index = epr.NODE_TYPES_REV[component_type]
        for index in self.epanet_model[component_type]:
            data = self.epanet_model[component_type][index]
            en.addnode(
                ph=self.epanet_model_proj,
                id=data['Name'],
                nodeType=type_index
            )
            index_new = en.getnodeindex(
                ph=self.epanet_model_proj,
                id=data['Name']
            )
            self.epanet_model[component_type][index]['IndexNew'] = index_new

    def _generate_junctions(self, component_type: str):
        self._create_nodes(component_type)
        for index in self.epanet_model[component_type]:
            data = self.epanet_model[component_type][index]
            patterns = self.epanet_model['Pattern']
            self.epanet_model_proj = epw.add_junction_data(
                self.epanet_model_proj, data, patterns
            )

    def _generate_reservoirs(self, component_type: str):
        self._create_nodes(component_type)
        for index in self.epanet_model[component_type]:
            data = self.epanet_model[component_type][index]
            patterns = self.epanet_model['Pattern']
            self.epanet_model_proj = epw.add_reservoir_data(
                self.epanet_model_proj, data, patterns
            )

    def _generate_tanks(self, component_type: str):
        self._create_nodes(component_type)
        for index in self.epanet_model[component_type]:
            data = self.epanet_model[component_type][index]
            curves = self.epanet_model['Curve']
            self.epanet_model_proj = epw.add_tank_data(
                self.epanet_model_proj, data, curves
            )

    def _post_components(self, access_token: str, component_type: str):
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
            print('\nPosting {}s'.format(component_type))
            method = getattr(nlw, method_name)
            options = self.epanet_model['Options']
            network_name = self.name
            for index in self.epanet_model[component_type]:
                data = self.epanet_model[component_type][index]
                data_json = method(data, options, network_name)
                # print('\ndata_json = \n{}'.format(data_json))
                if data_json:
                    fc.create_entity(access_token, data_json,
                                     replace_existing=False)

    def post_network_model(self, client_id: str, client_secret: str):
        if self.epanet_model is None:
            raise RuntimeError(
                'Error: No model available to post. Load model from .inp file '
                'before attempting to generate and post entities')
        access_token = fc.get_access_token(client_id, client_secret)
        # fc.delete_network(access_token)  # Remove once networks are identified
        for component in self.epanet_model:
            self._post_components(access_token, component)

    def get_network_model(self, client_id: str, client_secret: str):
        self.fiware_model = nlr.model_from_fiware(client_id, client_secret)
        self.fiware_model_proj = en.createproject()

        print('self.fiware_model = \n', self.fiware_model)

        # # Get entities in JSON-LD format
        # components = ['Pattern', 'Curve', 'Reservoir', 'Junction', 'Tank',
        #               'Pipe', 'Pump', 'Valve']
        # for component in components:
        #     entities = fc.retrieve_entities(access_token, component)

        #     for entity in entities:
        #         print('entity id = \n', entity['id'])

        #     # print('response = \n{}\n\n'.format(entities))
        #     # print('type(entities) =', type(entities))


    #     # Process JSON-LD
