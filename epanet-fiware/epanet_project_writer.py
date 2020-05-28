import epanet.toolkit as en
from enumerations import QualityInfo


def set_qual_info(
        proj, info: QualityInfo):
    en.setqualtype(
        ph=proj,
        qualType=info.QualType,
        chemName=info.ChemName,
        chemUnits=info.ChemUnits,
        traceNode=info.TraceNode)
    return proj


def set_link_value(
        proj, link_id: int, prop: int, value: float):
    link_index = en.getlinkindex(ph=proj, id=link_id)
    en.setlinkvalue(ph=proj, index=link_index, property=prop, value=value)
    return proj


def set_node_value(
        proj, node_id: int, prop: int, value: float):
    node_index = en.getnodeindex(ph=proj, id=node_id)
    en.setnodevalue(ph=proj, index=node_index, property=prop, value=value)
    return proj
