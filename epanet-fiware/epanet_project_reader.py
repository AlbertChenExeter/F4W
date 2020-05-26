from typing import NamedTuple, List, Union
import epanet.toolkit as en

from enumerations import LinkTypes, NodeTypes
import enumerations as enu


Count = NamedTuple('Count', [
    ('Nodes', int),
    ('Links', int),
    ('Patterns', int),
    ('Curves', int),
    ('Controls', int),
    ('Rules', int)
])


LinkCommonData = NamedTuple('LinkCommonData', [
    ('Name', str),
    ('StartNodeIndex', int),
    ('EndNodeIndex', int),
    ('StartNodeID', str),
    ('EndNodeID', str),
    ('StartNodeType', str),
    ('EndNodeType', str),
    ('InitStatus', int),
    ('KBulk', float),
    ('KWall', float),
    ('LinkType', int),
    ('VerticesX', Union[int, List[float]]),
    ('VerticesY', Union[int, List[float]]),
])


NodeCommonData = NamedTuple('NodeCommonData', [
    ('Name', str),
    ('Position', List[float]),
    ('Elevation', float),
    ('InitQuality', float),
    ('SourceQuality', float),
    ('SourcePattern', int),
    ('SourcePatternName', str),
    ('SourceType', int),
    ('NodeType', int)
])


def get_node_position(proj, node_id: int, prop: None):
    node_index = en.getnodeindex(ph=proj, id=node_id)
    try:
        position = en.getcoord(ph=proj, index=node_index)
    except Exception:
        position = [0, 0]
    return position


def get_name(proj, node_or_link_id: int, prop: None):
    return node_or_link_id


def get_link_curve_name(proj, link_id: int, prop: int):
    curve_index = get_link_value(proj, link_id, prop)
    if curve_index in [0, None]:
        return None
    return en.getcurveid(ph=proj, index=int(curve_index))


def get_node_curve_name(proj, node_id: int, prop: int):
    curve_index = get_node_value(proj, node_id, prop)
    if curve_index in [0, None]:
        return None
    return en.getcurveid(ph=proj, index=int(curve_index))


def get_link_patten_name(proj, link_id: int, prop: int):
    pattern_index = get_link_value(proj, link_id, prop)
    if pattern_index in [0, None]:
        return None
    return en.getpatternid(ph=proj, index=int(pattern_index))


def get_node_patten_name(proj, node_id: int, prop: int):
    pattern_index = get_node_value(proj, node_id, prop)
    if pattern_index in [0, None]:
        return None
    return en.getpatternid(ph=proj, index=int(pattern_index))


def get_link_node_id(proj, link_id: int, location: int):
    link_index = en.getlinkindex(ph=proj, id=link_id)
    link_node_indices = en.getlinknodes(ph=proj, index=link_index)
    return en.getnodeid(proj, link_node_indices[location])


def get_link_vertices(proj, link_id: int, axis: int):
    link_index = en.getlinkindex(ph=proj, id=link_id)
    num_vertices = en.getvertexcount(proj, link_index)
    if num_vertices == 0:
        return None
    return [en.getvertex(proj, link_index, vertex)[axis]
            for vertex in range(1, num_vertices + 1)]


def get_link_type(proj, link_id: int, prop: int):
    link_index = en.getlinkindex(ph=proj, id=link_id)
    return en.getlinktype(ph=proj, index=link_index)


def get_node_type(proj, node_id: int, prop: int):
    node_index = en.getnodeindex(ph=proj, id=node_id)
    return en.getnodetype(ph=proj, index=node_index)


def get_link_value(proj, link_id: int, prop: int):
    link_index = en.getlinkindex(ph=proj, id=link_id)
    return en.getlinkvalue(ph=proj, index=link_index, property=prop)


def get_qual_info(proj, info: enu.QualityInfo):
    info = en.getqualinfo(ph=proj)
    return enu.QualityInfo(
        QualType=info[0],
        ChemName=info[1],
        ChemUnits=info[2],
        TraceNode=info[3])


def get_node_value(proj, node_id: int, prop: int):
    node_index = en.getnodeindex(ph=proj, id=node_id)
    try:
        return en.getnodevalue(ph=proj, index=node_index, property=prop)
    except:
        return None


def get_model(inp_file: str, rpt_file: str):
    model = empty_model_dict()
    proj = en.createproject()
    en.open(ph=proj, inpFile=inp_file,
            rptFile=rpt_file, outFile='')
    count = get_component_count(proj)
    # Initialise individual links
    for index in range(1, count.Links + 1):
        component_type = en.getlinktype(proj, index)
        model[enu.LinkTypes(component_type).name][index] = None
    # Initialise individual nodes and coordinates
    for index in range(1, count.Nodes+1):
        component_type = en.getnodetype(proj, index)
        model[enu.NodeTypes(component_type).name][index] = None
        model['coordinates'][index] = {}

    # Initialise patterns
    for index in range(1, count.Patterns+1):
        model['Pattern'][index] = None

    # Initialise curves
    for index in range(1, count.Curves+1):
        model['Curve'][index] = None

    # Get data for every component
    model['Times'] = get_times(proj)
    model['Options'] = get_options(proj)
    for index in model['Junction']:
        data = get_node_junction_data(proj, index)
        model['Junction'][index] = data
        model['coordinates'][index]['x'] = data['Position'][0]
        model['coordinates'][index]['y'] = data['Position'][1]
    for index in model['Reservoir']:
        data = get_node_reservoir_data(proj, index)
        model['Reservoir'][index] = data
        model['coordinates'][index]['x'] = data['Position'][0]
        model['coordinates'][index]['y'] = data['Position'][1]
    for index in model['Tank']:
        data = get_node_reservoir_data(proj, index)
        data = get_node_tank_data(proj, index)
        model['Tank'][index] = data
        model['coordinates'][index]['x'] = data['Position'][0]
        model['coordinates'][index]['y'] = data['Position'][1]
    for index in model['CheckValvePipe']:
        data = get_link_pipe_data(proj, index)
        model['CheckValvePipe'][index] = data
    for index in model['Pipe']:
        data = get_link_pipe_data(proj, index)
        model['Pipe'][index] = data
    for index in model['Pump']:
        data = get_link_pump_data(proj, index)
        model['Pump'][index] = data
    for index in model['PRValve']:
        data = get_link_valve_data(proj, index)
        model['PRValve'][index] = data
    for index in model['PSValve']:
        data = get_link_valve_data(proj, index)
        model['PSValve'][index] = data
    for index in model['PBValve']:
        data = get_link_valve_data(proj, index)
        model['PBValve'][index] = data
    for index in model['FCValve']:
        data = get_link_valve_data(proj, index)
        model['FCValve'][index] = data
    for index in model['TCValve']:
        data = get_link_valve_data(proj, index)
        model['TCValve'][index] = data
    for index in model['GPValve']:
        data = get_link_valve_data(proj, index)
        model['GPValve'][index] = data
    for index in model['Pattern']:
        data = get_pattern_data(proj, index)
        model['Pattern'][index] = data
    for index in model['Curve']:
        data = get_curve_data(proj, index)
        model['Curve'][index] = data
    for index in model['Control']:
        data = get_control_data(proj, index)
        model['Control'][index] = data
#     for index in model['Rule']:
#         data = epr.get_rule_data(proj, index)
#         model['Rule'][index] = data
    return model


def empty_model_dict():
    model = {}
    model['coordinates'] = {}
    model['Pattern'] = {}
    model['Curve'] = {}
    model['Control'] = {}
    model['Rule'] = {}
    model['Options'] = {}
    model['Times'] = {}
    for key in NodeTypes:
        model[key.name] = {}
    for key in LinkTypes:
        model[key.name] = {}
    return model


def get_times(epanet_proj) -> dict:
    pattern_start = en.gettimeparam(epanet_proj, en.PATTERNSTART)
    if pattern_start != 0:
        print("""WARNING: Pattern start time is non-zero."""
              """This will be set to zero in FIWARE integration""")
    return {
        'Duration': en.gettimeparam(epanet_proj, en.DURATION),
        'HydraulicStep': en.gettimeparam(epanet_proj, en.HYDSTEP),
        'QualityStep': en.gettimeparam(epanet_proj, en.QUALSTEP),
        'PatternStart': en.gettimeparam(epanet_proj, en.PATTERNSTART),
        'ReportStep': en.gettimeparam(epanet_proj, en.REPORTSTEP),
        'ReportStart': en.gettimeparam(epanet_proj, en.REPORTSTART),
        'RuleStep': en.gettimeparam(epanet_proj, en.RULESTEP),
        'Statistic': en.gettimeparam(epanet_proj, en.STATISTIC),
        'StartTime': en.gettimeparam(epanet_proj, en.STARTTIME),
    }


def get_options(epanet_proj) -> dict:
    quality_type, chem_name, chem_units, trace_node_index = en.getqualinfo(
        epanet_proj
    )
    if trace_node_index != 0:
        trace_node_id = en.getnodeid(epanet_proj, trace_node_index)
    else:
        trace_node_id = ''
    return {
        'FlowUnits': en.getflowunits(epanet_proj),
        'Trials': en.getoption(epanet_proj, en.TRIALS),
        'Accuracy': en.getoption(epanet_proj, en.ACCURACY),
        'Tolerance': en.getoption(epanet_proj, en.TOLERANCE),
        'EmitterExponent': en.getoption(epanet_proj, en.EMITEXPON),
        'GlobalDemandMultiplier': en.getoption(epanet_proj, en.DEMANDMULT),
        'HeadError': en.getoption(epanet_proj, en.HEADERROR),
        'FlowChange': en.getoption(epanet_proj, en.FLOWCHANGE),
        'HeadLossFormula': en.getoption(epanet_proj, en.HEADLOSSFORM),
        'GlobalEfficiency': en.getoption(epanet_proj, en.GLOBALEFFIC),
        'GlobalEnergyPrice': en.getoption(epanet_proj, en.GLOBALPRICE),
        'GlobalEnergyPatternIndex': en.getoption(
            epanet_proj, en.GLOBALPATTERN),
        'DemandCharge': en.getoption(epanet_proj, en.DEMANDCHARGE),
        'SpecificGravity': en.getoption(epanet_proj, en.SP_GRAVITY),
        'SpecificViscosity': en.getoption(epanet_proj, en.SP_VISCOS),
        'Unbalanced': en.getoption(epanet_proj, en.UNBALANCED),
        'CheckFreq': en.getoption(epanet_proj, en.CHECKFREQ),
        'MaxCheck': en.getoption(epanet_proj, en.MAXCHECK),
        'DampLimit': en.getoption(epanet_proj, en.DAMPLIMIT),
        'SpecificDiffusivity': en.getoption(epanet_proj, en.SP_DIFFUS),
        'BulkOrder': en.getoption(epanet_proj, en.BULKORDER),
        'WallOrder': en.getoption(epanet_proj, en.WALLORDER),
        'TankOrder': en.getoption(epanet_proj, en.TANKORDER),
        'ConcenLimit': en.getoption(epanet_proj, en.CONCENLIMIT),
        'QualityType': quality_type,
        'ChemName': chem_name,
        'ChemUnits': chem_units,
        'TraceNodeIndex': trace_node_index,
        'TraceNodeID': trace_node_id
    }


def get_component_count(epanet_proj) -> Count:
    num_nodes = en.getcount(ph=epanet_proj, object=en.NODECOUNT)
    num_links = en.getcount(ph=epanet_proj, object=en.LINKCOUNT)
    num_patterns = en.getcount(ph=epanet_proj, object=en.PATCOUNT)
    num_curves = en.getcount(ph=epanet_proj, object=en.CURVECOUNT)
    num_controls = en.getcount(ph=epanet_proj, object=en.CONTROLCOUNT)
    num_rules = en.getcount(ph=epanet_proj, object=en.RULECOUNT)
    return Count(num_nodes, num_links, num_patterns,
                 num_curves, num_controls, num_rules)


def get_pattern_data(epanet_proj, index: int) -> dict:
    length = en.getpatternlen(ph=epanet_proj, index=index)
    values = [en.getpatternvalue(epanet_proj, index, step)
              for step in range(1, length + 1)]
    return {
        'Name': en.getpatternid(epanet_proj, index),
        'Length': length,
        'Values': values,
        'PatternStep': en.gettimeparam(epanet_proj, en.PATTERNSTEP)
    }


def get_curve_data(epanet_proj, index: int) -> dict:
    length = en.getcurvelen(ph=epanet_proj, index=index)
    # x and y values returned from getpatternvalue
    x_values = [en.getcurvevalue(epanet_proj, index, step)[0]
                for step in range(1, length + 1)]
    y_values = [en.getcurvevalue(epanet_proj, index, step)[1]
                for step in range(1, length + 1)]
    return {
        'Name': en.getcurveid(epanet_proj, index),
        'Length': length,
        'XValues': x_values,
        'YValues': y_values,
        'Type': en.getcurvetype(epanet_proj, index)
    }


def get_control_data(epanet_proj, index: int) -> dict:
    component_type, link_index, setting, node_index, level = en.getcontrol(
        ph=epanet_proj, index=index)
    return {
        'Type': component_type,
        'LinkIndex': link_index,
        'Setting': setting,
        'NodeIndex': node_index,
        'Level': level
    }


def _get_link_vertices(epanet_proj, link_index: int):
    num_vertices = en.getvertexcount(epanet_proj, link_index)
    if num_vertices == 0:
        return [None, None]
    x_coords = [en.getvertex(epanet_proj, link_index, vertex)[0]
                for vertex in range(1, num_vertices + 1)]
    y_coords = [en.getvertex(epanet_proj, link_index, vertex)[1]
                for vertex in range(1, num_vertices + 1)]
    return [x_coords, y_coords]


def _get_link_common_data(
        epanet_proj, index: int) -> LinkCommonData:
    link_node_indices = en.getlinknodes(epanet_proj, index)
    [vertices_x, vertices_y] = _get_link_vertices(epanet_proj, index)
    return LinkCommonData(
        Name=en.getlinkid(epanet_proj, index),
        StartNodeIndex=link_node_indices[0],
        EndNodeIndex=link_node_indices[1],
        StartNodeID=en.getnodeid(epanet_proj, link_node_indices[0]),
        EndNodeID=en.getnodeid(epanet_proj, link_node_indices[1]),
        StartNodeType=en.getnodetype(epanet_proj, link_node_indices[0]),
        EndNodeType=en.getnodetype(epanet_proj, link_node_indices[1]),
        InitStatus=en.getlinkvalue(epanet_proj, index, en.INITSTATUS),
        KBulk=en.getlinkvalue(epanet_proj, index, en.KBULK),
        KWall=en.getlinkvalue(epanet_proj, index, en.KWALL),
        LinkType=en.getlinktype(epanet_proj, index),
        VerticesX=vertices_x,
        VerticesY=vertices_y
    )


def _get_node_common_data(
        epanet_proj, index: int) -> NodeCommonData:
    try:
        source_quality = en.getnodevalue(epanet_proj, index, en.SOURCEQUAL)
        source_type = en.getnodevalue(epanet_proj, index, en.SOURCETYPE)
    except Exception:
        source_quality = None
        source_type = None
    try:
        source_pattern = int(en.getnodevalue(epanet_proj, index, en.SOURCEPAT))
        source_pattern_name = en.getpatternid(epanet_proj, source_pattern)
    except Exception:
        source_pattern = None
        source_pattern_name = None
    try:
        position = en.getcoord(epanet_proj, index)
    except Exception:
        position = [0, 0]
    return NodeCommonData(
        Name=en.getnodeid(epanet_proj, index),
        Position=position,
        Elevation=en.getnodevalue(epanet_proj, index, en.ELEVATION),
        InitQuality=en.getnodevalue(epanet_proj, index, en.INITQUAL),
        SourceQuality=source_quality,
        SourcePattern=source_pattern,
        SourcePatternName=source_pattern_name,
        SourceType=source_type,
        NodeType=en.getnodetype(epanet_proj, index)
    )


def get_node_junction_data(
        epanet_proj, index: int) -> dict:
    common_data = _get_node_common_data(epanet_proj, index)
    pattern_index = int(en.getnodevalue(epanet_proj, index, en.PATTERN))
    if pattern_index > 0:
        pattern_name = en.getpatternid(epanet_proj, pattern_index)
    else:
        pattern_name = None
    return {
        'Name': common_data.Name,
        'Position': common_data.Position,
        'Elevation': common_data.Elevation,
        'InitQuality': common_data.InitQuality,
        'SourceQuality': common_data.SourceQuality,
        'SourcePattern': common_data.SourcePattern,
        'SourcePatternName': common_data.SourcePatternName,
        'SourceType': common_data.SourceType,
        'BaseDemand': en.getnodevalue(epanet_proj, index, en.BASEDEMAND),
        'DemandPattern': pattern_index,
        'DemandPatternName': pattern_name,
        'Emitter': en.getnodevalue(epanet_proj, index, en.EMITTER),
        'NodeType': common_data.NodeType
    }


def get_node_reservoir_data(
        epanet_proj, index: int) -> dict:
    common_data = _get_node_common_data(epanet_proj, index)
    return {
        'Name': common_data.Name,
        'Position': common_data.Position,
        'Elevation': common_data.Elevation,
        'InitQuality': common_data.InitQuality,
        'SourceQuality': common_data.SourceQuality,
        'SourcePattern': common_data.SourcePattern,
        'SourcePatternName': common_data.SourcePatternName,
        'SourceType': common_data.SourceType,
        'NodeType': common_data.NodeType
    }


def get_node_tank_data(
        epanet_proj, index: int) -> dict:
    common_data = _get_node_common_data(epanet_proj, index)
    volume_curve_index = int(en.getnodevalue(epanet_proj, index, en.VOLCURVE))
    if volume_curve_index > 0:
        volume_curve_name = en.getcurveid(epanet_proj, volume_curve_index)
    else:
        volume_curve_name = None
    return {
        'Name': common_data.Name,
        'Position': common_data.Position,
        'Elevation': common_data.Elevation,
        'InitQuality': common_data.InitQuality,
        'SourceQuality': common_data.SourceQuality,
        'SourcePattern': common_data.SourcePattern,
        'SourcePatternName': common_data.SourcePatternName,
        'SourceType': common_data.SourceType,
        'InitLevel': en.getnodevalue(epanet_proj, index, en.TANKLEVEL),
        'InitVolume': en.getnodevalue(epanet_proj, index, en.INITVOLUME),
        'MaxVolume': en.getnodevalue(epanet_proj, index, en.MAXVOLUME),
        'MinLevel': en.getnodevalue(epanet_proj, index, en.MINLEVEL),
        'MaxLevel': en.getnodevalue(epanet_proj, index, en.MAXLEVEL),
        'Diameter': en.getnodevalue(epanet_proj, index, en.TANKDIAM),
        'MinVolume': en.getnodevalue(epanet_proj, index, en.MINVOLUME),
        'VolumeCurveIndex': volume_curve_index,
        'VolumeCurveName': volume_curve_name,
        'CanOverflow': en.getnodevalue(epanet_proj, index, en.CANOVERFLOW),
        'MixModel': en.getnodevalue(epanet_proj, index, en.MIXMODEL),
        'MixZoneVolume': en.getnodevalue(epanet_proj, index, en.MIXZONEVOL),
        'MixFraction': en.getnodevalue(epanet_proj, index, en.MIXFRACTION),
        'KBulk': en.getnodevalue(epanet_proj, index, en.TANK_KBULK),
        'NodeType': common_data.NodeType
    }


def get_link_pipe_data(
        epanet_proj, index: int) -> dict:
    common_data = _get_link_common_data(epanet_proj, index)
    if common_data.LinkType == 0:
        init_status = 2
    else:
        init_status = common_data.InitStatus
    return {
        'Name': common_data.Name,
        'StartNodeIndex': common_data.StartNodeIndex,
        'EndNodeIndex': common_data.EndNodeIndex,
        'StartNodeID': common_data.StartNodeID,
        'EndNodeID': common_data.EndNodeID,
        'StartNodeType': common_data.StartNodeType,
        'EndNodeType': common_data.EndNodeType,
        'InitStatus': init_status,
        'KBulk': common_data.KBulk,
        'KWall': common_data.KWall,
        'Length': en.getlinkvalue(epanet_proj, index, en.LENGTH),
        'Diameter': en.getlinkvalue(epanet_proj, index, en.DIAMETER),
        'Roughness': en.getlinkvalue(epanet_proj, index, en.ROUGHNESS),
        'MinorLossCoeff': en.getlinkvalue(epanet_proj, index, en.MINORLOSS),
        'LinkType': common_data.LinkType,
        'VerticesX': common_data.VerticesX,
        'VerticesY': common_data.VerticesY
    }


def get_link_valve_data(
        epanet_proj, index: int) -> dict:
    common_data = _get_link_common_data(epanet_proj, index)
    return {
        'Name': common_data.Name,
        'StartNodeIndex': common_data.StartNodeIndex,
        'EndNodeIndex': common_data.EndNodeIndex,
        'StartNodeID': common_data.StartNodeID,
        'EndNodeID': common_data.EndNodeID,
        'StartNodeType': common_data.StartNodeType,
        'EndNodeType': common_data.EndNodeType,
        'InitStatus': common_data.InitStatus,
        'Diameter': en.getlinkvalue(epanet_proj, index, en.DIAMETER),
        'MinorLossCoeff': en.getlinkvalue(epanet_proj, index, en.MINORLOSS),
        'InitSetting': en.getlinkvalue(epanet_proj, index, en.INITSETTING),
        'LinkType': common_data.LinkType,
        'VerticesX': common_data.VerticesX,
        'VerticesY': common_data.VerticesY
    }


def get_link_pump_data(
        epanet_proj, index: int) -> dict:
    common_data = _get_link_common_data(epanet_proj, index)
    pattern_index = int(en.getlinkvalue(epanet_proj, index, en.LINKPATTERN))
    if pattern_index > 0:
        pattern_name = en.getpatternid(epanet_proj, pattern_index)
    else:
        pattern_name = None
    h_curve_index = int(en.getlinkvalue(epanet_proj, index, en.PUMP_HCURVE))
    if h_curve_index > 0:
        h_curve_name = en.getcurveid(epanet_proj, h_curve_index)
    else:
        h_curve_name = None
    e_curve_index = int(en.getlinkvalue(epanet_proj, index, en.PUMP_ECURVE))
    if e_curve_index > 0:
        e_curve_name = en.getcurveid(epanet_proj, e_curve_index)
    else:
        e_curve_name = None
    e_pattern_index = int(en.getlinkvalue(epanet_proj, index, en.PUMP_EPAT))
    if e_pattern_index > 0:
        e_pattern_name = en.getpatternid(epanet_proj, e_pattern_index)
    else:
        e_pattern_name = None
    return {
        'Name': common_data.Name,
        'StartNodeIndex': common_data.StartNodeIndex,
        'EndNodeIndex': common_data.EndNodeIndex,
        'StartNodeID': common_data.StartNodeID,
        'EndNodeID': common_data.EndNodeID,
        'StartNodeType': common_data.StartNodeType,
        'EndNodeType': common_data.EndNodeType,
        'InitStatus': common_data.InitStatus,
        'InitSetting': en.getlinkvalue(epanet_proj, index, en.INITSETTING),
        'Pattern': pattern_index,
        'PatternName': pattern_name,
        'PowerRating': en.getlinkvalue(epanet_proj, index, en.PUMP_POWER),
        'HCurveIndex': h_curve_index,
        'HCurveName': h_curve_name,
        'ECurveIndex': e_curve_index,
        'ECurveName': e_curve_name,
        'ECost': en.getlinkvalue(epanet_proj, index, en.PUMP_ECOST),
        'EPattern': e_pattern_index,
        'EPatternName': e_pattern_name,
        'LinkType': common_data.LinkType,
        'VerticesX': common_data.VerticesX,
        'VerticesY': common_data.VerticesY
    }
