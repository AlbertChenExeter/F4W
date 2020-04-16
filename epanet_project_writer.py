from typing import Optional
import epanet.toolkit as en
import numpy as np
import math
import epanet_project_reader as epr


def populate_project(model_dict: dict, rpt_file: str):
    units_type = int(model_dict['Options'].FlowUnits)
    head_loss_type = int(model_dict['Options'].HeadLossFormula)
    proj = en.createproject()
    en.init(ph=proj,
            rptFile=rpt_file, outFile='',
            unitsType=units_type, headLossType=head_loss_type)
    for component in model_dict:
        proj, model_dict = _generate_components(proj, component, model_dict)
    return proj


def _generate_components(proj, component_type: str, model_dict: dict):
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
        method = globals()[method_name]
        proj, model_dict = method(proj, component_type, model_dict)
    return proj, model_dict


def _set_times(proj, component_type: str, model_dict: dict):
    time_data = model_dict[component_type]
    en.settimeparam(proj, en.DURATION, time_data.Duration)
    en.settimeparam(proj, en.HYDSTEP, time_data.HydraulicStep)
    en.settimeparam(proj, en.QUALSTEP, time_data.QualityStep)
    en.settimeparam(proj, en.PATTERNSTEP, time_data.PatternStep)
    en.settimeparam(proj, en.PATTERNSTART, time_data.PatternStep)
    en.settimeparam(proj, en.REPORTSTEP, time_data.ReportStep)
    en.settimeparam(proj, en.REPORTSTART, time_data.ReportStart)
    en.settimeparam(proj, en.RULESTEP, time_data.RuleStep)
    en.settimeparam(proj, en.STATISTIC, time_data.Statistic)
    en.settimeparam(proj, en.STARTTIME, time_data.StartTime)
    return proj, model_dict


def _set_options(proj, component_type: str, model_dict: dict):
    options_data = model_dict[component_type]
    junctions = model_dict['Junction']
    tanks = model_dict['Tank']
    reservoirs = model_dict['Reservoir']
    en.setoption(proj, en.TRIALS, options_data.Trials)
    en.setoption(proj, en.ACCURACY, options_data.Accuracy)
    en.setoption(proj, en.TOLERANCE, options_data.Tolerance)
    en.setoption(proj, en.EMITEXPON, options_data.EmitterExponent)
    en.setoption(proj, en.DEMANDMULT, options_data.GlobalDemandMultiplier)
    en.setoption(proj, en.HEADERROR, options_data.HeadError)
    en.setoption(proj, en.FLOWCHANGE, options_data.FlowChange)
    en.setoption(proj, en.HEADLOSSFORM, options_data.HeadLossFormula)
    en.setoption(proj, en.GLOBALEFFIC, options_data.GlobalEfficiency)
    en.setoption(proj, en.GLOBALPRICE, options_data.GlobalEnergyPrice)
    en.setoption(proj, en.GLOBALPATTERN, options_data.GlobalEnergyPatternIndex)
    en.setoption(proj, en.DEMANDCHARGE, options_data.DemandCharge)
    en.setoption(proj, en.SP_GRAVITY, options_data.SpecificGravity)
    en.setoption(proj, en.SP_VISCOS, options_data.SpecificViscosity)
    en.setoption(proj, en.UNBALANCED, options_data.Unbalanced)
    en.setoption(proj, en.CHECKFREQ, options_data.CheckFreq)
    en.setoption(proj, en.MAXCHECK, options_data.MaxCheck)
    en.setoption(proj, en.DAMPLIMIT, options_data.DampLimit)
    en.setoption(proj, en.SP_DIFFUS, options_data.SpecificDiffusivity)
    en.setoption(proj, en.BULKORDER, options_data.BulkOrder)
    en.setoption(proj, en.WALLORDER, options_data.WallOrder)
    en.setoption(proj, en.TANKORDER, options_data.TankOrder)
    en.setoption(proj, en.CONCENLIMIT, options_data.ConcenLimit)
    index_trace_node_old = options_data.TraceNodeIndex
    if index_trace_node_old != 0:
        nodes = {**junctions, **tanks, **reservoirs}
        index_trace_node_new = nodes[index_trace_node_old]['IndexNew']
    else:
        index_trace_node_new = ''
    en.setqualtype(
        proj, options_data.QualityType, options_data.ChemName,
        options_data.ChemUnits, index_trace_node_new
    )
    return proj, model_dict


def _generate_curves(proj, component_type: str, model_dict: dict):
    for index in model_dict[component_type]:
        curve_data = model_dict[component_type][index]
        en.addcurve(ph=proj, id=curve_data['Name'])
        index_new = en.getcurveindex(ph=proj, id=curve_data['Name'])
        model_dict[component_type][index]['IndexNew'] = index_new
        en.setcurve(
            ph=proj,
            index=index_new,
            xValues=make_array(curve_data['XValues']),
            yValues=make_array(curve_data['YValues']),
            nPoints=curve_data['Length']
        )
    return proj, model_dict


def _generate_patterns(proj, component_type: str, model_dict: dict):
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        en.addpattern(ph=proj, id=data['Name'])
        index_new = en.getpatternindex(ph=proj, id=data['Name'])
        model_dict[component_type][index]['IndexNew'] = index_new
        en.setpattern(
            ph=proj,
            index=index_new,
            values=make_array(data['Values']),
            len=data['Length']
        )
    return proj, model_dict


def _create_links(proj, component_type: str, model_dict: dict):
    type_index = epr.LINK_TYPES_REV[component_type]
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        en.addlink(
            ph=proj,
            id=data['Name'],
            linkType=type_index,
            fromNode=data['StartNodeID'],
            toNode=data['EndNodeID']
        )
        index_new = en.getlinkindex(proj, data['Name'])
        model_dict[component_type][index]['IndexNew'] = index_new
        proj = add_link_data(
            proj,
            model_dict[component_type][index]
        )
    return proj, model_dict


def _generate_pipes(proj, component_type: str, model_dict: dict):
    proj, model_dict = _create_links(proj, component_type, model_dict)
    for index in model_dict[component_type]:
        pipe_data = model_dict[component_type][index]
        proj = add_pipe_data(proj, pipe_data)
    return proj, model_dict


def _generate_valves(proj, component_type: str, model_dict: dict):
    proj, model_dict = _create_links(proj, component_type, model_dict)
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        proj = add_valve_data(proj, data)
    return proj, model_dict


def _generate_pumps(proj, component_type: str, model_dict: dict):
    proj, model_dict = _create_links(proj, component_type, model_dict)
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        curves = model_dict['Curve']
        proj = add_pump_data(proj, data, curves)
    return proj, model_dict


def _create_nodes(proj, component_type: str, model_dict: dict):
    type_index = epr.NODE_TYPES_REV[component_type]
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        en.addnode(ph=proj, id=data['Name'], nodeType=type_index)
        index_new = en.getnodeindex(ph=proj, id=data['Name'])
        model_dict[component_type][index]['IndexNew'] = index_new
    return proj, model_dict


def _generate_junctions(proj, component_type: str, model_dict: dict):
    proj, model_dict = _create_nodes(proj, component_type, model_dict)
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        patterns = model_dict['Pattern']
        proj = add_junction_data(
            proj, data, patterns
        )
    return proj, model_dict


def _generate_reservoirs(proj, component_type: str, model_dict: dict):
    proj, model_dict = _create_nodes(proj, component_type, model_dict)
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        patterns = model_dict['Pattern']
        proj = add_reservoir_data(
            proj, data, patterns
        )
    return proj, model_dict


def _generate_tanks(proj, component_type: str, model_dict: dict):
    proj, model_dict = _create_nodes(proj, component_type, model_dict)
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        curves = model_dict['Curve']
        proj = add_tank_data(
            proj, data, curves
        )
    return proj, model_dict


def make_array(values):
    dbl_arr = en.doubleArray(len(values))
    for i in range(len(values)):
        dbl_arr[i] = values[i]
    return dbl_arr


def level(diameter: float, volume: float,
          volume_curve: Optional[np.array]):
    # Need to update to use volume curve if provided
    radius = diameter / 2
    area = math.pi * radius**2
    return volume / area


def add_link_data(generated_proj, link_data: dict):
    en.setlinkvalue(
        ph=generated_proj,
        index=link_data['IndexNew'],
        property=en.KBULK,
        value=link_data['KBulk']
    )
    en.setlinkvalue(
        ph=generated_proj,
        index=link_data['IndexNew'],
        property=en.KWALL,
        value=link_data['KWall']
    )
    return generated_proj


def add_pipe_data(generated_proj, pipe_data: dict):
    en.setpipedata(
        ph=generated_proj,
        index=pipe_data['IndexNew'],
        length=pipe_data['Length'],
        diam=pipe_data['Diameter'],
        rough=pipe_data['Roughness'],
        mloss=pipe_data['MinorLossCoeff']
    )
    # Set initial status if not a check valve pipe
    if pipe_data['LinkType'] == 1:
        en.setlinkvalue(
            ph=generated_proj,
            index=pipe_data['IndexNew'],
            property=en.INITSTATUS,
            value=pipe_data['InitStatus']
        )
    return generated_proj


def add_valve_data(generated_proj, valve_data: dict):
    en.setlinkvalue(
        ph=generated_proj,
        index=valve_data['IndexNew'],
        property=en.LENGTH,
        value=valve_data['Length']
    )
    en.setlinkvalue(
        ph=generated_proj,
        index=valve_data['IndexNew'],
        property=en.DIAMETER,
        value=valve_data['Diameter']
    )
    en.setlinkvalue(
        ph=generated_proj,
        index=valve_data['IndexNew'],
        property=en.ROUGHNESS,
        value=valve_data['Roughness']
    )
    if valve_data['MinorLossCoeff'] != 0:
        en.setlinkvalue(
            ph=generated_proj,
            index=valve_data['IndexNew'],
            property=en.MINORLOSS,
            value=valve_data['MinorLossCoeff']
        )
    if valve_data['InitSetting'] >= 0:
        en.setlinkvalue(
            ph=generated_proj,
            index=valve_data['IndexNew'],
            property=en.INITSETTING,
            value=valve_data['InitSetting']
        )
    return generated_proj


def add_pump_data(generated_proj, pump_data: dict,
                  curves: dict):
    en.setlinkvalue(
        ph=generated_proj,
        index=pump_data['IndexNew'],
        property=en.INITSTATUS,
        value=pump_data['InitStatus']
    )
    en.setlinkvalue(
        ph=generated_proj,
        index=pump_data['IndexNew'],
        property=en.INITSETTING,
        value=pump_data['InitSetting']
    )
    index_h_curve_old = pump_data['HCurveIndex']
    if index_h_curve_old != 0:
        index_h_curve_new = curves[
            index_h_curve_old]['IndexNew']
        en.setheadcurveindex(
            ph=generated_proj,
            linkIndex=pump_data['IndexNew'],
            curveIndex=index_h_curve_new
        )
    else:
        en.setlinkvalue(
            ph=generated_proj,
            index=pump_data['IndexNew'],
            property=en.PUMP_POWER,
            value=pump_data['PowerRating']
        )
    if index_h_curve_old != pump_data['ECurveIndex']:
        en.setlinkvalue(
            ph=generated_proj,
            index=pump_data['IndexNew'],
            property=en.PUMP_ECURVE,
            value=pump_data['ECurveIndex']
        )
    if index_h_curve_old != pump_data['ECost']:
        en.setlinkvalue(
            ph=generated_proj,
            index=pump_data['IndexNew'],
            property=en.PUMP_ECOST,
            value=pump_data['ECost']
        )
    if index_h_curve_old != pump_data['EPattern']:
        en.setlinkvalue(
            ph=generated_proj,
            index=pump_data['IndexNew'],
            property=en.PUMP_EPAT,
            value=pump_data['EPattern']
        )
    return generated_proj


def add_junction_data(generated_proj, junction_data: dict,
                      patterns: dict):
    index_demand_pattern_old = junction_data['DemandPattern']
    if index_demand_pattern_old == 0:
        pattern_id = ''
    else:
        index_demand_pattern_new = patterns[
            index_demand_pattern_old]['IndexNew']
        pattern_id = en.getpatternid(
            ph=generated_proj,
            index=index_demand_pattern_new
        )
    en.setjuncdata(
        ph=generated_proj,
        index=junction_data['IndexNew'],
        elev=junction_data['Elevation'],
        dmnd=junction_data['BaseDemand'],
        dmndpat=pattern_id
    )
    generated_proj = _set_source(generated_proj, junction_data, patterns)
    return generated_proj


def add_reservoir_data(generated_proj, reservoir_data: dict,
                       patterns: dict):
    en.setnodevalue(
        ph=generated_proj,
        index=reservoir_data['IndexNew'],
        property=en.ELEVATION,
        value=reservoir_data['Elevation']
    )
    # Need to extract Head pattern from inp file and set
    # (not sure how to extract?)
    generated_proj = _set_source(generated_proj, reservoir_data, patterns)
    return generated_proj


def add_tank_data(generated_proj, tank_data: dict,
                  curves: dict):
    index_volume_curve_old = tank_data['VolumeCurveIndex']
    init_level = level(
        diameter=tank_data['Diameter'],
        volume=tank_data['InitVolume'],
        volume_curve=index_volume_curve_old
    )
    if index_volume_curve_old:
        index_volume_curve_new = curves[
            index_volume_curve_old]['IndexNew']
        volume_curve_id = en.getcurveid(
            ph=generated_proj,
            index=index_volume_curve_new
        )
    else:
        volume_curve_id = ''
    en.settankdata(
        ph=generated_proj,
        index=tank_data['IndexNew'],
        elev=tank_data['Elevation'],
        initlvl=init_level,
        minlvl=tank_data['MinLevel'],
        maxlvl=tank_data['MaxLevel'],
        diam=tank_data['Diameter'],
        minvol=tank_data['MinVolume'],
        volcurve=volume_curve_id
    )
    generated_proj = _set_source(generated_proj, tank_data, curves)
    return generated_proj


def _set_source(generated_proj, node_data: dict,
                patterns: dict):
    index_source_pattern_old = node_data['SourcePattern']
    if index_source_pattern_old is not None:
        index_source_pattern_new = patterns[
            index_source_pattern_old]['IndexNew']
        en.setnodevalue(
            ph=generated_proj,
            index=node_data['IndexNew'],
            property=en.SOURCEPAT,
            value=index_source_pattern_new
        )
    if node_data['SourceQuality'] is not None:
        en.setnodevalue(
            ph=generated_proj,
            index=node_data['IndexNew'],
            property=en.SOURCEQUAL,
            value=node_data['SourceQuality']
        )
    if node_data['SourceType'] is not None:
        en.setnodevalue(
            ph=generated_proj,
            index=node_data['IndexNew'],
            property=en.SOURCETYPE,
            value=node_data['SourceType']
        )
    return generated_proj
