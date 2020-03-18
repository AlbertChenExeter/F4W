from typing import NamedTuple, List
import pandas as pd
import epanet.toolkit as en


Count = NamedTuple('Count', [
    ('Nodes', int),
    ('Links', int)
])


LinkCommonData = NamedTuple('LinkCommonData', [
    ('Name', str),
    ('Type', int),
    ('LinkNodeIndices', List[int]),
    ('StartNodeID', str),
    ('EndNodeID', str),
    ('InitStatus', int),
    ('KBulk', float),
    ('KWall', float)
])


LinkPipeData = NamedTuple('LinkPipeData', [
    ('Length', float),
    ('Diameter', float),
    ('Roughness', float),
    ('MinorLossCoeff', float)
])


LinkValveData = NamedTuple('LinkValveData', [
    ('Length', float),
    ('Diameter', float),
    ('Roughness', float),
    ('MinorLossCoeff', float),
    ('InitSetting', int)
])


LinkPumpData = NamedTuple('LinkPumpData', [
    ('InitSetting', int),
    ('Pattern', int),
    ('PowerRating', float),
    ('HCurveIndex', int),
    ('ECurveIndex', int),
    ('ECost', float),
    ('EPattern', int)
])


NodeCommonData = NamedTuple('NodeCommonData', [
    ('Name', str),
    ('Type', int),
    ('Position', List[float]),
    ('Elevation', float),
    ('InitQuality', float),
    ('SourceQuality', float),
    ('SourcePattern', int),
    ('SourceType', int)
])


NodeJunctionData = NamedTuple('NodeJunctionData', [
    ('BaseDemand', float),
    ('DemandPattern', int),
    ('Emitter', float)
])


NodeReservoirData = NamedTuple('NodeReservoirData', [
    ('Head', float)
])


NodeTankData = NamedTuple('NodeTankData', [
    ('InitVolume', float),
    ('MaxVolume', float),
    ('MinLevel', float),
    ('MaxLevel', float),
    ('Diameter', float),
    ('MinVolume', float),
    ('VolumeCurveIndex', int),
    ('CanOverflow', int),
    ('MixModel', int),
    ('MixZoneVolume', float),
    ('MixFraction', float),
    ('KBulk', float)
])


def get_component_count(epanet_proj) -> Count:
    num_nodes = en.getcount(ph=epanet_proj, object=en.NODECOUNT)
    num_links = en.getcount(ph=epanet_proj, object=en.LINKCOUNT)
    return Count(num_nodes, num_links)


def get_link_common_data(
        epanet_proj, index: int) -> LinkCommonData:
    link_node_indices = en.getlinknodes(epanet_proj, index)
    return LinkCommonData(
        Name=en.getlinkid(epanet_proj, index),
        Type=en.getlinktype(epanet_proj, index),
        LinkNodeIndices=link_node_indices,
        StartNodeID=en.getnodeid(epanet_proj, link_node_indices[0]),
        EndNodeID=en.getnodeid(epanet_proj, link_node_indices[1]),
        InitStatus=en.getlinkvalue(epanet_proj, index, en.INITSTATUS),
        KBulk=en.getlinkvalue(epanet_proj, index, en.KBULK),
        KWall=en.getlinkvalue(epanet_proj, index, en.KWALL)
    )


def get_node_common_data(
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
        Name=en.getnodeid(epanet_proj, index),
        Type=en.getnodetype(epanet_proj, index),
        Position=en.getcoord(epanet_proj, index),
        Elevation=en.getnodevalue(epanet_proj, index, en.ELEVATION),
        InitQuality=en.getnodevalue(epanet_proj, index, en.INITQUAL),
        SourceQuality=source_quality,
        SourcePattern=source_pattern,
        SourceType=source_type
    )


def get_node_junction_data(
        epanet_proj, index: int) -> NodeJunctionData:
    return NodeJunctionData(
        BaseDemand=en.getnodevalue(epanet_proj, index, en.BASEDEMAND),
        DemandPattern=en.getnodevalue(epanet_proj, index, en.PATTERN),
        Emitter=en.getnodevalue(epanet_proj, index, en.EMITTER)
    )


def get_node_reservoir_data(
        epanet_proj, index: int) -> NodeReservoirData:
    return NodeReservoirData(
        Head=en.getnodevalue(epanet_proj, index, en.HEAD)
    )


def get_node_tank_data(
        epanet_proj, index: int) -> NodeTankData:
    return NodeTankData(
        InitVolume=en.getnodevalue(epanet_proj, index, en.INITVOLUME),
        MaxVolume=en.getnodevalue(epanet_proj, index, en.MAXVOLUME),
        MinLevel=en.getnodevalue(epanet_proj, index, en.MINLEVEL),
        MaxLevel=en.getnodevalue(epanet_proj, index, en.MAXLEVEL),
        Diameter=en.getnodevalue(epanet_proj, index, en.TANKDIAM),
        MinVolume=en.getnodevalue(epanet_proj, index, en.MINVOLUME),
        VolumeCurveIndex=en.getnodevalue(epanet_proj, index, en.VOLCURVE),
        CanOverflow=en.getnodevalue(epanet_proj, index, en.CANOVERFLOW),
        MixModel=en.getnodevalue(epanet_proj, index, en.MIXMODEL),
        MixZoneVolume=en.getnodevalue(epanet_proj, index, en.MIXZONEVOL),
        MixFraction=en.getnodevalue(epanet_proj, index, en.MIXFRACTION),
        KBulk=en.getnodevalue(epanet_proj, index, en.TANK_KBULK)
    )


def get_link_pipe_data(
        epanet_proj, index: int) -> LinkPipeData:
    return LinkPipeData(
        Length=en.getlinkvalue(epanet_proj, index, en.LENGTH),
        Diameter=en.getlinkvalue(epanet_proj, index, en.DIAMETER),
        Roughness=en.getlinkvalue(epanet_proj, index, en.DIAMETER),
        MinorLossCoeff=en.getlinkvalue(epanet_proj, index, en.DIAMETER)
    )


def get_link_valve_data(
        epanet_proj, index: int) -> LinkValveData:
    return LinkValveData(
        Length=en.getlinkvalue(epanet_proj, index, en.LENGTH),
        Diameter=en.getlinkvalue(epanet_proj, index, en.DIAMETER),
        Roughness=en.getlinkvalue(epanet_proj, index, en.DIAMETER),
        MinorLossCoeff=en.getlinkvalue(epanet_proj, index, en.DIAMETER),
        InitSetting=en.getlinkvalue(epanet_proj, index, en.INITSETTING)
    )


def get_link_pump_data(
        epanet_proj, index: int) -> LinkPumpData:
    return LinkPumpData(
        InitSetting=en.getlinkvalue(epanet_proj, index, en.INITSETTING),
        Pattern=en.getlinkvalue(epanet_proj, index, en.LINKPATTERN),
        PowerRating=en.getlinkvalue(epanet_proj, index, en.PUMP_POWER),
        HCurveIndex=en.getlinkvalue(epanet_proj, index, en.PUMP_HCURVE),
        ECurveIndex=en.getlinkvalue(epanet_proj, index, en.PUMP_ECURVE),
        ECost=en.getlinkvalue(epanet_proj, index, en.PUMP_ECOST),
        EPattern=en.getlinkvalue(epanet_proj, index, en.PUMP_EPAT)
    )
