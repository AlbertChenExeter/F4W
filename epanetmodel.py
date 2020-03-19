import epanet.toolkit as en
from typing import Union, Optional
import numpy as np
import math
import ctypes

import epanet_project_reader as epr
from epanet_simulation import simulate, OutputsDynamic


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


link_types_rev = {v: k for k, v in link_types.items()}
node_types_rev = {v: k for k, v in node_types.items()}


class EPAnetModel:
    def __init__(self, network_name: str,
                 filename: Optional[str] = None,
                 output_path: Optional[str] = '.'):
        self.name = network_name
        self.inp_file = filename
        self.rpt_file = '{}/{}.rpt'.format(output_path, self.name)
        self.model = {}
        self.inp_proj_result = None
        self.generated_proj_result = None
        self.inp_proj = None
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
        for key in node_types:
            self.model[node_types[key]] = {}
        for key in link_types:
            self.model[link_types[key]] = {}
        
        # Initialise individual links
        for index in range(1, count.Links + 1):
            component_type = en.getlinktype(self.inp_proj, index)
            self.model[link_types[component_type]][index] = None

        # Initialise individual nodes and coordinates
        for index in range(1, count.Nodes+1):
            component_type = en.getnodetype(self.inp_proj, index)
            self.model[node_types[component_type]][index] = None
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

        # en.close(ph=self.inp_proj)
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
        for index in self.model['Pattern']:
            data = epr.get_pattern_data(self.inp_proj, index)
            self.model['Pattern'][index] = data

    def _populate_curves(self, component_type: str):
        for index in self.model['Curve']:
            data = epr.get_curve_data(self.inp_proj, index)
            self.model['Curve'][index] = data

    def _populate_controls(self, component_type: str):
        for index in self.model['Control']:
            data = epr.get_control_data(self.inp_proj, index)
            self.model['Control'][index] = data

    # def _populate_rules(self, component_type: str):
    #     for index in self.model['Rule']:
    #         data = epr.get_rule_data(self.inp_proj, index)
    #         self.model['Rule'][index] = data

    def _populate_component_data(self, component_type: str):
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

    def simulate_from_inp(self):
        if self.inp_proj is None:
            raise RuntimeError('Error: No .inp to simulate')
        try:
            en.open(ph=self.inp_proj, inpFile=self.inp_file,
                    rptFile=self.rpt_file, outFile='')
            self.inp_proj_result = simulate(self.inp_proj)
        except Exception as err:
            raise RuntimeError(
                'Error running simulation from .inp file: {}'.format(err))

    def simulate_from_generated_model(self) -> OutputsDynamic:
        self._populate_project()
        return None

    def _populate_project(self):
        units_type = en.LPS
        head_loss_type = en.HW
        self.generated_proj = en.createproject()
        en.init(ph=self.generated_proj,
                rptFile=self.rpt_file, outFile='',
                unitsType=units_type, headLossType=head_loss_type)
        for component in self.model:
            self._generate_components(component)

    def _generate_components(self, component_type: str):
        # try:
        method_names = {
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
                xValues=make_array(data['XValues']),
                yValues=make_array(data['YValues']),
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
                values=make_array(data['Values']),
                len=data['Length']
            )

    def _generate_links(self, component_type: str):
        type_index = link_types_rev[component_type]
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            en.addlink(
                ph=self.generated_proj,
                id=data['Name'],
                linkType=type_index,
                fromNode=data['StartNodeID'],
                toNode=data['EndNodeID']
            )
            index_new = en.getlinkindex(
                ph=self.generated_proj,
                id=data['Name']
            )
            self.model[component_type][index]['IndexNew'] = index_new
            en.setlinkvalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.KBULK,
                value=data['KBulk']
            )
            en.setlinkvalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.KWALL,
                value=data['KWall']
            )

    def _generate_pipes(self, component_type: str):
        self._generate_links(component_type)
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            en.setpipedata(
                ph=self.generated_proj,
                index=data['IndexNew'],
                length=data['Length'],
                diam=data['Diameter'],
                rough=data['Roughness'],
                mloss=data['MinorLossCoeff']
            )
            en.setlinkvalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.INITSTATUS,
                value=data['InitStatus']
            )

    def _generate_valves(self, component_type: str):
        self._generate_links(component_type)
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            en.setlinkvalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.LENGTH,
                value=data['Length']
            )
            en.setlinkvalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.DIAMETER,
                value=data['Diameter']
            )
            en.setlinkvalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.ROUGHNESS,
                value=data['Roughness']
            )
            if data['MinorLossCoeff'] != 0:
                en.setlinkvalue(
                    ph=self.generated_proj,
                    index=data['IndexNew'],
                    property=en.MINORLOSS,
                    value=data['MinorLossCoeff']
                )
            en.setlinkvalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.INITSETTING,
                value=data['InitSetting']
            )

    def _generate_pumps(self, component_type: str):
        self._generate_links(component_type)
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            en.setlinkvalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.INITSTATUS,
                value=data['InitStatus']
            )
            en.setlinkvalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.INITSETTING,
                value=data['InitSetting']
            )
            index_h_curve_old = data['HCurveIndex']
            if index_h_curve_old != 0:
                index_h_curve_new = self.model['Pattern'][
                    index_h_curve_old]['IndexNew']
                en.setheadcurveindex(
                    ph=self.generated_proj,
                    linkIndex=data['IndexNew'],
                    curveIndex=index_h_curve_new
                )
            else:
                en.setlinkvalue(
                    ph=self.generated_proj,
                    index=data['IndexNew'],
                    property=en.PUMP_POWER,
                    value=data['PowerRating']
                )
            if index_h_curve_old != data['ECurveIndex']:
                en.setlinkvalue(
                    ph=self.generated_proj,
                    index=data['IndexNew'],
                    property=en.PUMP_ECURVE,
                    value=data['ECurveIndex']
                )
            if index_h_curve_old != data['ECost']:
                en.setlinkvalue(
                    ph=self.generated_proj,
                    index=data['IndexNew'],
                    property=en.PUMP_ECOST,
                    value=data['ECost']
                )
            if index_h_curve_old != data['EPattern']:
                en.setlinkvalue(
                    ph=self.generated_proj,
                    index=data['IndexNew'],
                    property=en.PUMP_EPAT,
                    value=data['EPattern']
                )

    def _generate_nodes(self, component_type: str):
        type_index = node_types_rev[component_type]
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
        self._generate_nodes(component_type)
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            index_demand_pattern_old = data['DemandPattern']
            if index_demand_pattern_old == 0:
                pattern_id = ''
            else:
                index_demand_pattern_new = self.model['Pattern'][
                    index_demand_pattern_old]['IndexNew']
                pattern_id = en.getpatternid(
                    ph=self.generated_proj,
                    index=index_demand_pattern_new
                )
            en.setjuncdata(
                ph=self.generated_proj,
                index=data['IndexNew'],
                elev=data['Elevation'],
                dmnd=data['BaseDemand'],
                dmndpat=pattern_id
            )
            self._set_source(data)

    def _set_source(self, data: dict):
        index_source_pattern_old = data['SourcePattern']
        if index_source_pattern_old is not None:
            index_source_pattern_new = self.model['Pattern'][
                index_source_pattern_old]['IndexNew']
            en.setnodevalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.SOURCEPAT,
                value=index_source_pattern_new
            )
        if data['SourceQuality'] is not None:
            en.setnodevalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.SOURCEQUAL,
                value=data['SourceQuality']
            )
        if data['SourceType'] is not None:
            en.setnodevalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.SOURCETYPE,
                value=data['SourceType']
            )

    def _generate_reservoirs(self, component_type: str):
        self._generate_nodes(component_type)
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            en.setnodevalue(
                ph=self.generated_proj,
                index=data['IndexNew'],
                property=en.ELEVATION,
                value=data['Elevation']
            )
            self._set_source(data)
            # Need to extract Head pattern from inp file and set
            # (not sure how to extract?)

    def _generate_tanks(self, component_type: str):
        self._generate_nodes(component_type)
        for index in self.model[component_type]:
            data = self.model[component_type][index]
            index_volume_curve_old = data['VolumeCurveIndex']
            init_level = _init_level(
                diameter=data['Diameter'],
                init_volume=data['InitVolume'],
                volume_curve=index_volume_curve_old
            )
            if index_volume_curve_old:
                index_volume_curve_new = self.model['Curve'][
                    index_volume_curve_old]['IndexNew']
                volume_curve_id = en.getcurveid(
                    ph=self.generated_proj,
                    index=index_volume_curve_new
                )
            else:
                volume_curve_id = ''
            en.settankdata(
                ph=self.generated_proj,
                index=data['IndexNew'],
                elev=data['Elevation'],
                initlvl=init_level,
                minlvl=data['MinLevel'],
                maxlvl=data['MaxLevel'],
                diam=data['Diameter'],
                minvol=data['MinVolume'],
                volcurve=volume_curve_id
            )
            self._set_source(data)


def _init_level(diameter: float, init_volume: float,
                volume_curve: Optional[np.array]):
    # Need to update to use volume curve if provided
    radius = diameter / 2
    area = math.pi * radius**2
    return init_volume / area


def make_array(values):
    dbl_arr = en.doubleArray(len(values))
    for i in range(len(values)):
        dbl_arr[i] = values[i]
    return dbl_arr
