from enum import Enum, unique


@unique
class LinkTypes(Enum):
    CheckValvePipe = 0
    Pipe = 1
    Pump = 2
    PRValve = 3
    PSValve = 4
    PBValve = 5
    FCValve = 6
    TCValve = 7
    GPValve = 8


@unique
class NodeTypes(Enum):
    Junction = 0
    Reservoir = 1
    Tank = 2


@unique
class PipeProperties(Enum):
    Name = 'Name'
    LinkType = 'LinkType'
    StartNodeID = 'StartNodeID'
    EndNodeID = 'EndNodeID'
    KBulk = 'KBulk'
    KWall = 'KWall'
    Length = 'Length'
    Diameter = 'Diameter'
    Roughness = 'Roughness'
    MinorLossCoeff = 'MinorLossCoeff'
    InitStatus = 'InitStatus'


@unique
class ValveProperties(Enum):
    Name = 'Name'
    LinkType = 'LinkType'
    StartNodeID = 'StartNodeID'
    EndNodeID = 'EndNodeID'
    Diameter = 'Diameter'
    MinorLossCoeff = 'MinorLossCoeff'
    InitSetting = 'InitSetting'


@unique
class PumpProperties(Enum):
    Name = 'Name'
    LinkType = 'LinkType'
    StartNodeID = 'StartNodeID'
    EndNodeID = 'EndNodeID'
    InitStatus = 'InitStatus'
    InitSetting = 'InitSetting'
    HCurveName = 'HCurveName'
    PowerRating = 'PowerRating'
    ECurveName = 'ECurveName'
    ECost = 'ECost'
    EPatternName = 'EPatternName'


@unique
class JunctionProperties(Enum):
    Name = 'Name'
    NodeType = 'NodeType'
    InitQuality = 'InitQuality'
    DemandPatternName = 'DemandPatternName'
    Elevation = 'Elevation'
    BaseDemand = 'BaseDemand'
    Emitter = 'Emitter'


@unique
class TankProperties(Enum):
    Name = 'Name'
    NodeType = 'NodeType'
    InitQuality = 'InitQuality'
    VolumeCurveName = 'VolumeCurveName'
    Elevation = 'Elevation'
    InitLevel = 'InitLevel'
    MinLevel = 'MinLevel'
    MaxLevel = 'MaxLevel'
    Diameter = 'Diameter'
    MinVolume = 'MinVolume'


@unique
class ReservoirProperties(Enum):
    Name = 'Name'
    NodeType = 'NodeType'
    InitQuality = 'InitQuality'
    Elevation = 'Elevation'
