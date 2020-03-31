import epanet.toolkit as en
from typing import Optional
from enum import Enum
import json

import epanet_project_reader as epr
import epanet_project_writer as epw
from epanet_simulation import simulate_df, simulate_rpt, OutputsDynamic
import epanet_simulation as es
import fiware_connection as fc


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
        self.model = None
        self.inp_proj_result = None
        self.generated_proj_result = None
        self.inp_proj = None
        self.inp_proj_hyd_status = SimStatus.none
        self.inp_proj_hyd_results = {}
        self.inp_proj_qual_status = SimStatus.none
        self.generated_proj = None
        if filename:
            self._load_model_from_inp()

    def to_string(self):
        result = ''
        for key in self.model:
            result += key + ':' + str(len(self.model[key]))
            result += '\n'
        return result

    def _load_model_from_inp(self):
        self.inp_proj = en.createproject()
        self.model = {}
        # try:
        en.open(ph=self.inp_proj, inpFile=self.inp_file,
                rptFile=self.rpt_file, outFile='')
        count = epr.get_component_count(self.inp_proj)

        # Initialise dictionaries
        self.model['coordinates'] = {}
        self.model['Pattern'] = {}
        self.model['Curve'] = {}
        self.model['Control'] = {}
        self.model['Rule'] = {}
        self.model['Options'] = {}
        self.model['Times'] = {}
        for key in epr.NODE_TYPES:
            self.model[epr.NODE_TYPES[key]] = {}
        for key in epr.LINK_TYPES:
            self.model[epr.LINK_TYPES[key]] = {}

        # Initialise individual links
        for index in range(1, count.Links + 1):
            component_type = en.getlinktype(self.inp_proj, index)
            self.model[epr.LINK_TYPES[component_type]][index] = None

        # Initialise individual nodes and coordinates
        for index in range(1, count.Nodes+1):
            component_type = en.getnodetype(self.inp_proj, index)
            self.model[epr.NODE_TYPES[component_type]][index] = None
            self.model['coordinates'][index] = {}

        # Initialise patterns
        for index in range(1, count.Patterns+1):
            self.model['Pattern'][index] = None

        # Initialise curves
        for index in range(1, count.Curves+1):
            self.model['Curve'][index] = None

        # Initialise controls
        for index in range(1, count.Controls+1):
            self.model['Control'][index] = None

        # # Initialise rules
        # for index in range(1, count.Rules+1):
        #     self.model['Rule'][index] = None

        # Get data for every component
        for component in self.model:
            self._populate_component_data(component)

        return True

        # except Exception as err:
        #     raise RuntimeError('Error loading model: {}'.format(err))

    def _populate_coordinates(self, index: int, data: dict):
        self.model['coordinates'][index]['x'] = data['Position'][0]
        self.model['coordinates'][index]['y'] = data['Position'][1]

    def _populate_junctions(self, component_type: str):
        for index in self.model[component_type]:
            data = epr.get_node_junction_data(self.inp_proj, index)
            self.model[component_type][index] = data
            self._populate_coordinates(index, data)

    def _populate_reservoirs(self, component_type: str):
        for index in self.model[component_type]:
            data = epr.get_node_reservoir_data(self.inp_proj, index)
            self.model[component_type][index] = data
            self._populate_coordinates(index, data)

    def _populate_tanks(self, component_type: str):
        for index in self.model[component_type]:
            data = epr.get_node_tank_data(self.inp_proj, index)
            self.model[component_type][index] = data
            self._populate_coordinates(index, data)

    def _populate_pipes(self, component_type: str):
        for index in self.model[component_type]:
            data = epr.get_link_pipe_data(self.inp_proj, index)
            self.model[component_type][index] = data

    def _populate_valves(self, component_type: str):
        for index in self.model[component_type]:
            data = epr.get_link_valve_data(self.inp_proj, index)
            self.model[component_type][index] = data

    def _populate_pumps(self, component_type: str):
        for index in self.model[component_type]:
            data = epr.get_link_pump_data(self.inp_proj, index)
            self.model[component_type][index] = data

    def _populate_patterns(self, component_type: str):
        for index in self.model[component_type]:
            data = epr.get_pattern_data(self.inp_proj, index)
            self.model[component_type][index] = data

    def _populate_curves(self, component_type: str):
        for index in self.model[component_type]:
            data = epr.get_curve_data(self.inp_proj, index)
            self.model[component_type][index] = data

    def _populate_controls(self, component_type: str):
        for index in self.model[component_type]:
            data = epr.get_control_data(self.inp_proj, index)
            self.model[component_type][index] = data

    # def _populate_rules(self, component_type: str):
    #     for index in self.model[component_type]:
    #         data = epr.get_rule_data(self.inp_proj, index)
    #         self.model[component_type][index] = data

    def _populate_options(self, component_type: str):
        data = epr.get_options(self.inp_proj)
        self.model[component_type] = data

    def _populate_times(self, component_type: str):
        data = epr.get_times(self.inp_proj)
        self.model[component_type] = data

    def _populate_component_data(self, component_type: str):
        method_names = {
            'Times': '_populate_times',
            'Options': '_populate_options',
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

    def simulate_hyd_step_from_inp(self):
        if self.inp_proj_hyd_status == SimStatus.none:
            raise RuntimeError('Error: Hydraulic simulation not initialised. '
                               'Use init_hyd_from_inp()')
        if self.inp_proj_hyd_status in [SimStatus.finished, SimStatus.closed]:
            raise RuntimeError('Error: Hydraulic simulation already finished '
                               'and/or closed')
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
        if self.generated_proj is None:
            raise RuntimeError(
                'Error: No model loaded. Use populate_project() before '
                'attempting simulation')
        self.generated_proj_result = simulate_df(self.generated_proj)

    def populate_project(self):
        if self.model is None:
            raise RuntimeError(
                'Error: No model generated. Load model from .inp file or '
                'FIWARE before attempting to generate a project')
        units_type = int(self.model['Options'].FlowUnits)
        head_loss_type = int(self.model['Options'].HeadLossFormula)
        self.generated_proj = en.createproject()
        en.init(ph=self.generated_proj,
                rptFile=self.rpt_file, outFile='',
                unitsType=units_type, headLossType=head_loss_type)
        for component in self.model:
            self._generate_components(component)

    def _generate_components(self, component_type: str):
        # try:
        method_names = {
            'Times': '_set_times',
            'Options': '_set_options',
            'Junction': '_generate_junctions',
            'Reservoir': '_generate_reservoirs',
            'Tank': '_generate_tanks',
            'CheckValvePipe': '_generate_valves',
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
        data = self.model[component_type]
        self.generated_proj = epw.set_times(
            self.generated_proj, data
        )

    def _set_options(self, component_type: str):
        data = self.model[component_type]
        junctions = self.model['Junction']
        tanks = self.model['Tank']
        reservoirs = self.model['Reservoir']
        self.generated_proj = epw.set_options(
            self.generated_proj, data, junctions, tanks, reservoirs
        )

    def _generate_curves(self, component_type: str):
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            en.addcurve(
                ph=self.generated_proj,
                id=data['Name']
            )
            index_new = en.getcurveindex(
                ph=self.generated_proj,
                id=data['Name']
            )
            self.model[component_type][index]['IndexNew'] = index_new
            en.setcurve(
                ph=self.generated_proj,
                index=index_new,
                xValues=epw.make_array(data['XValues']),
                yValues=epw.make_array(data['YValues']),
                nPoints=data['Length']
            )

    def _generate_patterns(self, component_type: str):
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            en.addpattern(
                ph=self.generated_proj,
                id=data['Name']
            )
            index_new = en.getpatternindex(
                ph=self.generated_proj,
                id=data['Name']
            )
            self.model[component_type][index]['IndexNew'] = index_new
            en.setpattern(
                ph=self.generated_proj,
                index=index_new,
                values=epw.make_array(data['Values']),
                len=data['Length']
            )

    def _create_links(self, component_type: str):
        type_index = epr.LINK_TYPES_REV[component_type]
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            en.addlink(
                ph=self.generated_proj,
                id=data['Name'],
                linkType=type_index,
                fromNode=data['StartNodeID'],
                toNode=data['EndNodeID']
            )
            index_new = en.getlinkindex(self.generated_proj, data['Name'])
            self.model[component_type][index]['IndexNew'] = index_new
            self.generated_proj = epw.add_link_data(
                self.generated_proj,
                self.model[component_type][index]
            )

    def _generate_pipes(self, component_type: str):
        self._create_links(component_type)
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            self.generated_proj = epw.add_pipe_data(
                self.generated_proj, data
            )

    def _generate_valves(self, component_type: str):
        self._create_links(component_type)
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            self.generated_proj = epw.add_valve_data(
                self.generated_proj, data
            )

    def _generate_pumps(self, component_type: str):
        self._create_links(component_type)
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            patterns = self.model['Pattern']
            self.generated_proj = epw.add_pump_data(
                self.generated_proj, data, patterns
            )

    def _create_nodes(self, component_type: str):
        type_index = epr.NODE_TYPES_REV[component_type]
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            en.addnode(
                ph=self.generated_proj,
                id=data['Name'],
                nodeType=type_index
            )
            index_new = en.getnodeindex(
                ph=self.generated_proj,
                id=data['Name']
            )
            self.model[component_type][index]['IndexNew'] = index_new

    def _generate_junctions(self, component_type: str):
        self._create_nodes(component_type)
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            patterns = self.model['Pattern']
            self.generated_proj = epw.add_junction_data(
                self.generated_proj, data, patterns
            )

    def _generate_reservoirs(self, component_type: str):
        self._create_nodes(component_type)
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            patterns = self.model['Pattern']
            self.generated_proj = epw.add_reservoir_data(
                self.generated_proj, data, patterns
            )

    def _generate_tanks(self, component_type: str):
        self._create_nodes(component_type)
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            curves = self.model['Curve']
            self.generated_proj = epw.add_tank_data(
                self.generated_proj, data, curves
            )

    def _post_components(self, access_token: str, component_type: str):
        method_names = {
            # 'Times': '_post_times',
            # 'Options': '_post_options',
            # 'Junction': '_post_junctions',
            # 'Reservoir': '_post_reservoirs',
            # 'Tank': '_post_tanks',
            # 'CheckValvePipe': '_post_valves',
            # 'Pipe': '_post_pipes',
            # 'Pump': '_post_pumps',
            # 'PRValve': '_post_valves',
            # 'PSValve': '_post_valves',
            # 'PBValve': '_post_valves',
            # 'FCValve': '_post_valves',
            # 'TCValve': '_post_valves',
            # 'GPValve': '_post_valves',
            'Pattern': '_post_patterns',
            # 'Curve': '_post_curves'
        }
        method_name = method_names.get(component_type)
        if method_name:
            print('Posting {}'.format(component_type))
            method = getattr(self, method_name)
            return method(access_token, component_type)

    def _post_patterns(self, access_token: str, component_type: str):
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            entity_id = 'urn:ngsi-ld:{}:{}'.format(
                component_type, data['Name'])
            data_model_dict = {
                'id': entity_id,
                'type': component_type,
                'multipliers': {
                    'type': 'Property',
                    'value': data['Values'],
                    'unitCode': 'C62'   # C62 = no unit
                    },
                '@context': ['https://schema.lab.fiware.org/ld/context']
            }
            data_model_json = json.dumps(data_model_dict)
            print('\ndata_model_json = \n{}\n'.format(data_model_json))
            # Delete entities if already exist
            fc.delete_entity(access_token, entity_id)
            # POST new entities
            fc.create_entity(access_token, data_model_json)

    def _post_junctions(self, access_token: str, component_type: str):
        options_data = self.model['Options']
        print('\noptions_data = \n{}\n'.format(options_data))
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            entity_id = 'urn:ngsi-ld:{}:{}'.format(
                component_type, data['Name'])
            data_model_dict = {
                'id': entity_id,
                'type': component_type,
                'location': {
                    'type': 'GeoProperty',
                    'coordinates': data['Position']
                },
                'elevation': {
                    'type': 'Property',
                    'value': data['Elevation'],
                    'unitCode': 'xxx'
                    },
                'demandCategory': {
                    'type': 'Property',
                    'value': 'xxx',
                    'baseDemand': {
                        'type': 'Property',
                        'value': data['BaseDemand'],
                        'unitCode': 'xxx'
                    },
                    'demandPattern': {
                        'type': 'Relationship',
                        'object': 'urn:ngsi-ld:Pattern:{}'.format(
                            data['DemandPattern'])
                    }
                },
                'initialQuality': {
                    'type': 'Property',
                    'value': data['InitQuality'],
                    'unitCode': 'xxx'
                },
                'emitterCoefficient': {
                    'type': 'Property',
                    'value': data['Emitter'],
                    'unitCode': 'xxx'
                },
                '@context': ['https://schema.lab.fiware.org/ld/context']
            }
            if data['SourceType']:
                data_model_dict['sourceCategory'] = {
                    'type': 'Property',
                    'value': 'xxx',
                    'sourceType': {
                        'type': 'Property',
                        'value': data['SourceType'],
                    },
                    'sourceQuality': {
                        'type': 'Property',
                        'value': data['SourceQuality'],
                        'unitCode': 'xxx'
                    },
                    'sourcePattern': {
                        'type': 'Relationship',
                        'object': 'urn:ngsi-ld:Pattern:{}'.format(
                            data['SourcePattern'])
                    }
                }

            print('\ndata_model_dict = \n{}\n'.format(data_model_dict))
            data_model_json = json.dumps(data_model_dict)
            # Delete entities if already exist
            fc.delete_entity(access_token, entity_id)
            # POST new entities
            fc.create_entity(access_token, data_model_json)

    def _post_pipes(self, access_token: str, component_type: str):
        options_data = self.model['Options']
        print('\noptions_data = \n{}\n'.format(options_data))
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            data_model_dict = {
                'id': 'urn:ngsi-ld:{}:{}'.format(component_type, data['Name']),
                'type': component_type,
                'initialStatus': {
                    'type': 'Property',
                    'value': data['InitStatus']
                    },
                # 'status': {
                #     'type': 'Property',
                #     'value': data['InitStatus']
                #     },
                'length': {
                    'type': 'Property',
                    'value': data['Length'],
                    'unitCode': 'xxx'
                    },
                'diameter': {
                    'type': 'Property',
                    'value': data['Diameter'],
                    'unitCode': 'xxx'
                    },
                'roughness': {
                    'type': 'Property',
                    'value': data['Roughness'],
                    'unitCode': 'xxx'
                    },
                'minorLoss': {
                    'type': 'Property',
                    'value': data['MinorLossCoeff'],
                    'unitCode': 'xxx'
                    },
                'tag': {
                    'type': 'Property',
                    'value': 'xxx'
                    },
                'description': {
                    'type': 'Property',
                    'value': 'xxx'
                    },
                # Need to find node type for start and end node and replace in
                # startsAt and endsAt
                'startsAt': {
                    'type': 'Property',
                    'value': 'urn:ngsi-ld:{}:{}'.format(
                        'Node', data['StartNodeID']),
                    },
                'endsAt': {
                    'type': 'Property',
                    'value': 'urn:ngsi-ld:{}:{}'.format(
                        'Node', data['EndNodeID']),
                    },
                'bulkCoeff': {
                    'type': 'Property',
                    'value': options_data.BulkOrder,
                    'unitCode': 'xxx'
                    },
                'wallCoeff': {
                    'type': 'Property',
                    'value': options_data.WallOrder,
                    'unitCode': 'xxx'
                    },
                '@context': ['https://schema.lab.fiware.org/ld/context']
            }
            print('\ndata_model_dict = \n{}\n'.format(data_model_dict))

            # en.addlink(
            #     ph=self.generated_proj,
            #     id=data['Name'],
            #     linkType=type_index,
            #     fromNode=data['StartNodeID'],
            #     toNode=data['EndNodeID']
            # )
            # index_new = en.getlinkindex(self.generated_proj, data['Name'])
            # self.model[component_type][index]['IndexNew'] = index_new
            # self.generated_proj = epw.add_link_data(
            #     self.generated_proj,
            #     self.model[component_type][index]
            # )

    def post_network_model(self, client_id: str, client_secret: str):
        if self.model is None:
            raise RuntimeError(
                'Error: No model available to post. Load model from .inp file '
                'before attempting to generate and post entities')
        # Get access token
        access_token = fc.get_access_token(client_id, client_secret)
        # Generate JSON-LD for entities
        for component in self.model:
            self._post_components(access_token, component)


        # entity_id = 'urn:ngsi-ld:Beekeeper:3D7E6C75-D6A6-4986-B0FE-397C75926'
        # entity_type = 'Beekeeper'
        # entity_name_value = 'Franck'
        # temp_data_dict = {'id': entity_id,
        #                   'type': entity_type,
        #                   'name': {'type': 'Property',
        #                            'value': entity_name_value},
        #                   '@context': ['https://raw.githubusercontent.com/easy-global-market/ngsild-api-data-models/master/shared-jsonld-contexts/egm.jsonld',
        #                                'https://raw.githubusercontent.com/easy-global-market/ngsild-api-data-models/master/apic/jsonld-contexts/apic.jsonld',
        #                                'http://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld']}
        # temp_data_json = json.dumps(temp_data_dict)
        # # Delete entities if already exist
        # fc.delete_entity(access_token, entity_id)
        # # POST new entities
        # fc.create_entity(access_token, temp_data_json)

    # def get_network_model(self, client_id: str, client_secret: str):
    #     # Get entities in JSON-LD format


    #     # Process JSON-LD
