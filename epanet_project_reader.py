from typing import NamedTuple, List, Union
import epanet.toolkit as en


Count = NamedTuple('Count', [
    ('Nodes', int),
    ('Links', int),
    ('Patterns', int),
    ('Curves', int),
    ('Controls', int),
    ('Rules', int)
])


LinkCommonData = NamedTuple('LinkCommonData', [
    ('IndexNew', Union[int, None]),
    ('Name', str),
    ('StartNodeIndex', int),
    ('EndNodeIndex', int),
    ('StartNodeID', str),
    ('EndNodeID', str),
    ('InitStatus', int),
    ('KBulk', float),
    ('KWall', float)
])


# LinkPipeData = NamedTuple('LinkPipeData', [
#     ('IndexNew', Union[int, None]),
#     ('Name', str),
#     ('StartNodeIndex', int),
#     ('EndNodeIndex', int),
#     ('StartNodeID', str),
#     ('EndNodeID', str),
#     ('InitStatus', int),
#     ('KBulk', float),
#     ('KWall', float),
#     ('Length', float),
#     ('Diameter', float),
#     ('Roughness', float),
#     ('MinorLossCoeff', float)
# ])


# LinkValveData = NamedTuple('LinkValveData', [
#     ('IndexNew', Union[int, None]),
#     ('Name', str),
#     ('StartNodeIndex', int),
#     ('EndNodeIndex', int),
#     ('StartNodeID', str),
#     ('EndNodeID', str),
#     ('InitStatus', int),
#     ('KBulk', float),
#     ('KWall', float),
#     ('Length', float),
#     ('Diameter', float),
#     ('Roughness', float),
#     ('MinorLossCoeff', float),
#     ('InitSetting', int)
# ])


# LinkPumpData = NamedTuple('LinkPumpData', [
#     ('IndexNew', Union[int, None]),
#     ('Name', str),
#     ('StartNodeIndex', int),
#     ('EndNodeIndex', int),
#     ('StartNodeID', str),
#     ('EndNodeID', str),
#     ('InitStatus', int),
#     ('KBulk', float),
#     ('KWall', float),
#     ('InitSetting', int),
#     ('Pattern', int),
#     ('PowerRating', float),
#     ('HCurveIndex', int),
#     ('ECurveIndex', int),
#     ('ECost', float),
#     ('EPattern', int)
# ])


NodeCommonData = NamedTuple('NodeCommonData', [
    ('IndexNew', Union[int, None]),
    ('Name', str),
    ('Position', List[float]),
    ('Elevation', float),
    ('InitQuality', float),
    ('SourceQuality', float),
    ('SourcePattern', int),
    ('SourceType', int)
])


# NodeJunctionData = NamedTuple('NodeJunctionData', [
#     ('IndexNew', Union[int, None]),
#     ('Name', str),
#     ('Position', List[float]),
#     ('Elevation', float),
#     ('InitQuality', float),
#     ('SourceQuality', float),
#     ('SourcePattern', int),
#     ('SourceType', int),
#     ('BaseDemand', float),
#     ('DemandPattern', int),
#     ('Emitter', float)
# ])


# NodeReservoirData = NamedTuple('NodeReservoirData', [
#     ('IndexNew', Union[int, None]),
#     ('Name', str),
#     ('Position', List[float]),
#     ('Elevation', float),
#     ('InitQuality', float),
#     ('SourceQuality', float),
#     ('SourcePattern', int),
#     ('SourceType', int),
#     ('Head', float)
# ])


# NodeTankData = NamedTuple('NodeTankData', [
#     ('IndexNew', Union[int, None]),
#     ('Name', str),
#     ('Position', List[float]),
#     ('Elevation', float),
#     ('InitQuality', float),
#     ('SourceQuality', float),
#     ('SourcePattern', int),
#     ('SourceType', int),
#     ('InitVolume', float),
#     ('MaxVolume', float),
#     ('MinLevel', float),
#     ('MaxLevel', float),
#     ('Diameter', float),
#     ('MinVolume', float),
#     ('VolumeCurveIndex', int),
#     ('CanOverflow', int),
#     ('MixModel', int),
#     ('MixZoneVolume', float),
#     ('MixFraction', float),
#     ('KBulk', float)
# ])


# PatternData = NamedTuple('PatternData', [
#     ('IndexNew', Union[int, None]),
#     ('Name', str),
#     ('Length', int),
#     ('Values', List[float])
# ])


# CurveData = NamedTuple('CurveData', [
#     ('IndexNew', Union[int, None]),
#     ('Name', str),
#     ('Length', int),
#     ('Values', List[List[float]]),
#     ('Type', int),
# ])


# ControlData = NamedTuple('ControlData', [
#     ('IndexNew', Union[int, None]),
#     ('Type', int),
#     ('LinkIndex', int),
#     ('Setting', float),
#     ('NodeIndex', int),
#     ('Level', float),
# ])


# RuleData = NamedTuple('RuleData', [
#     ('IndexNew', int),
#     ('Name', str),
#     ('Length', int),
#     ('Values', List[float])
# ])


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
        'Values': values
    }


def get_curve_data(epanet_proj, index: int) -> dict:
    length = en.getcurvelen(ph=epanet_proj, index=index)
    # x and y values returned from getpatternvalue
    x_values = [en.getcurvevalue(epanet_proj, index, step)[0]
                for step in range(1, length + 1)]
    y_values = [en.getcurvevalue(epanet_proj, index, step)[1]
                for step in range(1, length + 1)]
    return {
        'IndexNew': None,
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
        'IndexNew': None,
        'Type': component_type,
        'LinkIndex': link_index,
        'Setting': setting,
        'NodeIndex': node_index,
        'Level': level
    }


# def get_rule_data(epanet_proj, index: int) -> RuleData:
#     length = en.getpatternlen(ph=epanet_proj, index=index)
#     values = [en.getpatternvalue(epanet_proj, index, step)
#               for step in range(1, length + 1)]
#     return RuleData(
#         IndexNew=None,
#         Name=en.getpatternid(epanet_proj, index),
#         Length=length,
#         Values=values
#     )


def _get_link_common_data(
        epanet_proj, index: int) -> LinkCommonData:
    link_node_indices = en.getlinknodes(epanet_proj, index)
    return LinkCommonData(
        IndexNew=None,
        Name=en.getlinkid(epanet_proj, index),
        StartNodeIndex=link_node_indices[0],
        EndNodeIndex=link_node_indices[1],
        StartNodeID=en.getnodeid(epanet_proj, link_node_indices[0]),
        EndNodeID=en.getnodeid(epanet_proj, link_node_indices[1]),
        InitStatus=en.getlinkvalue(epanet_proj, index, en.INITSTATUS),
        KBulk=en.getlinkvalue(epanet_proj, index, en.KBULK),
        KWall=en.getlinkvalue(epanet_proj, index, en.KWALL)
    )


def _get_node_common_data(
        epanet_proj, index: int) -> NodeCommonData:
    try:
        source_quality = en.getnodevalue(epanet_proj, index, en.SOURCEQUAL)
        source_pattern = en.getnodevalue(epanet_proj, index, en.SOURCEPAT)
        source_type = en.getnodevalue(epanet_proj, index, en.SOURCETYPE)
    except:
        source_quality = None
        source_pattern = None
        source_type = None
    return NodeCommonData(
        IndexNew=None,
        Name=en.getnodeid(epanet_proj, index),
        Position=en.getcoord(epanet_proj, index),
        Elevation=en.getnodevalue(epanet_proj, index, en.ELEVATION),
        InitQuality=en.getnodevalue(epanet_proj, index, en.INITQUAL),
        SourceQuality=source_quality,
        SourcePattern=source_pattern,
        SourceType=source_type
    )


def get_node_junction_data(
        epanet_proj, index: int) -> dict:
    common_data = _get_node_common_data(epanet_proj, index)
    return {
        'IndexNew': common_data.IndexNew,
        'Name': common_data.Name,
        'Position': common_data.Position,
        'Elevation': common_data.Elevation,
        'InitQuality': common_data.InitQuality,
        'SourceQuality': common_data.SourceQuality,
        'SourcePattern': common_data.SourcePattern,
        'SourceType': common_data.SourceType,
        'BaseDemand': en.getnodevalue(epanet_proj, index, en.BASEDEMAND),
        'DemandPattern': en.getnodevalue(epanet_proj, index, en.PATTERN),
        'Emitter': en.getnodevalue(epanet_proj, index, en.EMITTER)
    }


def get_node_reservoir_data(
        epanet_proj, index: int) -> dict:
    common_data = _get_node_common_data(epanet_proj, index)
    return {
        'IndexNew': common_data.IndexNew,
        'Name': common_data.Name,
        'Position': common_data.Position,
        'Elevation': common_data.Elevation,
        'InitQuality': common_data.InitQuality,
        'SourceQuality': common_data.SourceQuality,
        'SourcePattern': common_data.SourcePattern,
        'SourceType': common_data.SourceType,
        'Head': en.getnodevalue(epanet_proj, index, en.HEAD)
    }


def get_node_tank_data(
        epanet_proj, index: int) -> dict:
    common_data = _get_node_common_data(epanet_proj, index)
    return {
        'IndexNew': common_data.IndexNew,
        'Name': common_data.Name,
        'Position': common_data.Position,
        'Elevation': common_data.Elevation,
        'InitQuality': common_data.InitQuality,
        'SourceQuality': common_data.SourceQuality,
        'SourcePattern': common_data.SourcePattern,
        'SourceType': common_data.SourceType,
        'InitVolume': en.getnodevalue(epanet_proj, index, en.INITVOLUME),
        'MaxVolume': en.getnodevalue(epanet_proj, index, en.MAXVOLUME),
        'MinLevel': en.getnodevalue(epanet_proj, index, en.MINLEVEL),
        'MaxLevel': en.getnodevalue(epanet_proj, index, en.MAXLEVEL),
        'Diameter': en.getnodevalue(epanet_proj, index, en.TANKDIAM),
        'MinVolume': en.getnodevalue(epanet_proj, index, en.MINVOLUME),
        'VolumeCurveIndex': en.getnodevalue(epanet_proj, index, en.VOLCURVE),
        'CanOverflow': en.getnodevalue(epanet_proj, index, en.CANOVERFLOW),
        'MixModel': en.getnodevalue(epanet_proj, index, en.MIXMODEL),
        'MixZoneVolume': en.getnodevalue(epanet_proj, index, en.MIXZONEVOL),
        'MixFraction': en.getnodevalue(epanet_proj, index, en.MIXFRACTION),
        'KBulk': en.getnodevalue(epanet_proj, index, en.TANK_KBULK)
    }


def get_link_pipe_data(
        epanet_proj, index: int) -> dict:
    common_data = _get_link_common_data(epanet_proj, index)
    return {
        'IndexNew': common_data.IndexNew,
        'Name': common_data.Name,
        'StartNodeIndex': common_data.StartNodeIndex,
        'EndNodeIndex': common_data.EndNodeIndex,
        'StartNodeID': common_data.StartNodeID,
        'EndNodeID': common_data.EndNodeID,
        'InitStatus': common_data.InitStatus,
        'KBulk': common_data.KBulk,
        'KWall': common_data.KWall,
        'Length': en.getlinkvalue(epanet_proj, index, en.LENGTH),
        'Diameter': en.getlinkvalue(epanet_proj, index, en.DIAMETER),
        'Roughness': en.getlinkvalue(epanet_proj, index, en.DIAMETER),
        'MinorLossCoeff': en.getlinkvalue(epanet_proj, index, en.DIAMETER)
    }


def get_link_valve_data(
        epanet_proj, index: int) -> dict:
    common_data = _get_link_common_data(epanet_proj, index)
    return {
        'IndexNew': common_data.IndexNew,
        'Name': common_data.Name,
        'StartNodeIndex': common_data.StartNodeIndex,
        'EndNodeIndex': common_data.EndNodeIndex,
        'StartNodeID': common_data.StartNodeID,
        'EndNodeID': common_data.EndNodeID,
        'InitStatus': common_data.InitStatus,
        'KBulk': common_data.KBulk,
        'KWall': common_data.KWall,
        'Length': en.getlinkvalue(epanet_proj, index, en.LENGTH),
        'Diameter': en.getlinkvalue(epanet_proj, index, en.DIAMETER),
        'Roughness': en.getlinkvalue(epanet_proj, index, en.DIAMETER),
        'MinorLossCoeff': en.getlinkvalue(epanet_proj, index, en.DIAMETER),
        'InitSetting': en.getlinkvalue(epanet_proj, index, en.INITSETTING)
    }


def get_link_pump_data(
        epanet_proj, index: int) -> dict:
    common_data = _get_link_common_data(epanet_proj, index)
    return {
        'IndexNew': common_data.IndexNew,
        'Name': common_data.Name,
        'StartNodeIndex': common_data.StartNodeIndex,
        'EndNodeIndex': common_data.EndNodeIndex,
        'StartNodeID': common_data.StartNodeID,
        'EndNodeID': common_data.EndNodeID,
        'InitStatus': common_data.InitStatus,
        'KBulk': common_data.KBulk,
        'KWall': common_data.KWall,
        'InitSetting': en.getlinkvalue(epanet_proj, index, en.INITSETTING),
        'Pattern': en.getlinkvalue(epanet_proj, index, en.LINKPATTERN),
        'PowerRating': en.getlinkvalue(epanet_proj, index, en.PUMP_POWER),
        'HCurveIndex': en.getlinkvalue(epanet_proj, index, en.PUMP_HCURVE),
        'ECurveIndex': en.getlinkvalue(epanet_proj, index, en.PUMP_ECURVE),
        'ECost': en.getlinkvalue(epanet_proj, index, en.PUMP_ECOST),
        'EPattern': en.getlinkvalue(epanet_proj, index, en.PUMP_EPAT)
    }
