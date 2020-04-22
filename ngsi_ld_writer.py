from typing import NamedTuple, Union, List
import json
from enum import Enum
import math
import numpy as np
from convertbng.util import convert_lonlat

from epanet_project_reader import NODE_TYPES


class CoordinateSystem(Enum):
    undefined = '_undefined_to_wgs84'
    wgs84 = '_wgs84_to_wgs84'
    osgb = '_osgb_to_wgs84'


Units = NamedTuple('Units', [
    ('Concentration', Union[str, float]),
    ('Demand', Union[str, float]),
    ('DiameterPipes', Union[str, float]),
    ('DiameterTanks', Union[str, float]),
    ('Efficiency', Union[str, float]),
    ('Elevation', Union[str, float]),
    ('EmitterCoeff', Union[str, float]),
    ('Energy', Union[str, float]),
    ('Flow', Union[str, float]),
    ('Frictionfactor', Union[str, float]),
    ('Head', Union[str, float]),
    ('Length', Union[str, float]),
    ('MinorLossCoeff', Union[str, float]),
    ('Power', Union[str, float]),
    ('Pressure', Union[str, float]),
    ('ReactionCoeffBulk', Union[str, float]),
    ('ReactionCoeffWall0Order', Union[str, float]),
    ('ReactionCoeffWall1Order', Union[str, float]),
    ('RoughnessCoeffDW', Union[str, float]),
    ('RoughnessCoeffOther', Union[str, float]),
    ('SourceMassInjection', Union[str, float]),
    ('Velocity', Union[str, float]),
    ('Volume', Union[str, float]),
    ('WaterAge', Union[str, float]),
])


CURVE_TYPES = {
    0: 'LEVEL-VOLUME',      # EPANET VOLUME_CURVE
    1: 'FLOW-HEAD',         # EPANET PUMP_CURVE
    2: 'FLOW-EFFICIANCY',   # EPANET EFFIC_CURVE
    3: 'FLOW-HEADLOSS',     # EPANET HLOSS_CURVE
}


SOURCE_TYPES = {
    0: 'CONCEN',            # EPANET CONCEN
    1: 'MASS',              # EPANET MASS
    2: 'SETPOINT',          # EPANET SETPOINT
    3: 'FLOWPACED',         # EPANET FLOWPACED
}


MIXING_MODELS = {
    0: 'MIXED',     # EPANET MIX1 (Complete mix model)
    1: '2COMP',     # EPANET MIX2 (2-compartment model)
    2: 'FIFO',      # EPANET FIFO (First in, first out model)
    3: 'LIFO'       # EPANET LIFO (Last in, first out models)
}


VALVE_TYPES = {
    3: 'PRV',
    4: 'PSV',
    5: 'PBV',
    6: 'FCV',
    7: 'TCV',
    8: 'GPV',
}


STATUSES = {
    0: 'CLOSED',
    1: 'OPEN',
    2: 'CV'
}


STANDARD_UNITS = {
    'Concentration': 'M1',              # mg/l
    'Demand': 'G52',                    # m3/d
    'DiameterPipes': 'MMT',             # mm
    'DiameterTanks': 'MTR',             # meters
    'Efficiency': 'P1',                 # percent
    'Elevation': 'MTR',                 # meters
    'EmitterCoeff': 'G52',              # Currently m3/d. Should be m2/d (demand units divided by one unit of pressure drop, i.e. m^3/d/m), but no CEFACT code for this
    'Energy': 'KWH',                    # kWh
    'Flow': 'G52',                      # m3/d
    'Frictionfactor': 'C62',            # unitless
    'Head': 'MTR',                      # meters
    'Length': 'MTR',                    # meters
    'MinorLossCoeff': 'C62',            # unitless
    'Power': 'KWT',                     # kW
    'Pressure': 'MTR',                  # meters
    'ReactionCoeffBulk': 'E91',         # 1/d
    'ReactionCoeffWall0Order': 'RRC',   # mg/m2/day (not a CEFACT unit code but proposed in spec)
    'ReactionCoeffWall1Order': 'xxx',   # m/day
    'RoughnessCoeffDW': 'MMT',          # mm
    'RoughnessCoeffOther': 'C62',       # unitless
    'SourceMassInjection': 'xxx',       # ...
    'Velocity': 'MTS',                  # m/s
    'Volume': 'MTQ',                    # m
    'WaterAge': 'HUR',                  # hours
}


def _coordinates_to_wgs84(coords: List[float],
                          coordinate_system: CoordinateSystem) -> List[float]:
    method_name = coordinate_system.value
    method = globals()[method_name]
    return method(coords)


def _undefined_to_wgs84(coords: List[float]) -> List[float]:
    easting = float(coords[0])
    northing = float(coords[1])
    if any([
        easting > 90,
        easting < -90,
        northing > 180,
        northing < -180
    ]):
        raise RuntimeError(
            """Coordinates {} are not not in a suitable range for WGS84. """
            """Specify coordinate referencing system when initialising """
            """EPAnetModel""".format(coords))
    # Could scale to fit in same range as WGS84, but would need all
    # coordinates at once to do this
    return coords


def _wgs84_to_wgs84(coords: List[float]) -> List[float]:
    return coords


def _osgb_to_wgs84(coords: List[float]) -> List[float]:
    eastings = coords[0],
    northings = coords[1]
    [eastings_new, northings_new] = convert_lonlat(eastings, northings)
    if math.isnan(eastings_new[0]) or math.isnan(northings_new[0]):
        raise RuntimeError(
            """Error converting coordinates from OSGB to WGS84. """
            """Are the .inp file coordinates in an appropriate range?""")
    return [eastings_new[0], northings_new[0]]


def metric(flow_units_int: int):
    if flow_units_int >= 5:
        return True
    return False


def get_unit_conversion_factors(flow_units_int):
    if flow_units_int < 0 | flow_units_int > 9:
        raise ValueError(
            'Error: Invalid flow units')
    flow_conversions = {
        0: 2446.575545549,      # Cubic feet per second to m3/d
        1: 5.450992969,         # Gallons per minute to m3/d
        2: 3785.411784028,      # Million gallons per day to m3/d
        3: 4546.09,             # Imperial million gallons per day to m3/d
        4: 1233.481837547,      # Acre-feet per day to m3/d
        5: 86.4,                # Liters per second to m3/d
        6: 1.44,                # Liters per minute to m3/d
        7: 0.00000144,          # Million liters per day to m3/d
        8: 24,                  # Cubic meters per hour to m3/d
        9: 1,                   # Cubic meters per day to m3/d
    }
    if metric(flow_units_int):
        diameter_pipes = 1
        diameter_tanks = 1
        elevation = 1
        head = 1
        length = 1
        power = 1
        pressure = 1
        reaction_coeff_wall_0order = 1
        reaction_coeff_wall_1order = 1
        roughness_coeff_dw = 1
        velocity = 1
        volume = 1
    else:
        diameter_pipes = 25.4               # inches to mm
        diameter_tanks = 0.3048             # feet to meters
        elevation = 0.3048                  # feet to meters
        head = 0.3048                       # feet to meters
        length = 0.3048                     # feet to meters
        power = 1 / 1.341                   # hp to kW
        pressure = 0.70324961490205         # psi to meters
        reaction_coeff_wall_0order = 1 / (0.3048 ** 2)  # mass/sq-ft/day to mass/sq-m/day
        reaction_coeff_wall_1order = 0.3048  # ft/day to m/day
        roughness_coeff_dw = 0.3048         # millifeet to mm
        velocity = 0.3048                   # ft/s to m/s
        volume = 0.3048 ** 3                # ft3 to m3

    return Units(
        Concentration=1,
        Demand=flow_conversions[flow_units_int],
        DiameterPipes=diameter_pipes,
        DiameterTanks=diameter_tanks,
        Efficiency=1,
        Elevation=elevation,
        EmitterCoeff=flow_conversions[flow_units_int] / pressure,  # Demand units divided byone unit of pressure drop. For example m^3/hr/m or MQS/MTR
        Energy=1,
        Flow=flow_conversions[flow_units_int],
        Frictionfactor=1,
        Head=head,
        Length=length,
        MinorLossCoeff=1,
        Power=power,
        Pressure=pressure,
        ReactionCoeffBulk=1,
        ReactionCoeffWall0Order=reaction_coeff_wall_0order,
        ReactionCoeffWall1Order=reaction_coeff_wall_1order,
        RoughnessCoeffDW=roughness_coeff_dw,
        RoughnessCoeffOther=1,
        SourceMassInjection=1,
        Velocity=velocity,
        Volume=volume,
        WaterAge=1
    )


def json_ld_pattern(data: dict, options: dict, network_name: str,
                    coordinate_system: CoordinateSystem) -> json:
    entity_id = 'urn:ngsi-ld:Pattern:{}:{}'.format(network_name, data['Name'])
    data_model_dict = {
        'id': entity_id,
        'type': 'Pattern',
        'multipliers': {
            'type': 'Property',
            'value': data['Values'],
            'unitCode': 'C62'   # C62 = no unit
            },
        'timeStep': {
            'type': 'Property',
            'value': data['PatternStep'],
            'unitCode': 'SEC'
        },
        '@context': [
            'https://schema.lab.fiware.org/ld/context'
        ]
    }
    return data_model_dict


def json_ld_curve(data: dict, options: dict, network_name: str,
                  coordinate_system: CoordinateSystem) -> json:
    # Return None if curve is a generic type (i.e. unused)
    if data['Type'] == 4:
        return None
    entity_id = 'urn:ngsi-ld:Curve:{}:{}'.format(network_name, data['Name'])
    flow_units = options['FlowUnits']
    conversion_factors = get_unit_conversion_factors(flow_units)
    x_array = np.asarray(data['XValues'])
    y_array = np.asarray(data['YValues'])
    if data['Type'] == 0:
        x_data = x_array * conversion_factors.Elevation
        x_unit = STANDARD_UNITS['Elevation']
        y_data = y_array * conversion_factors.Volume
        y_unit = STANDARD_UNITS['Volume']
    else:
        x_data = x_array * conversion_factors.Flow
        x_unit = STANDARD_UNITS['Flow']
        if data['Type'] == 3:
            y_data = y_array
            y_unit = 'C62'
        else:
            y_data = y_array * conversion_factors.Elevation
            y_unit = STANDARD_UNITS['Elevation']
    data_model_dict = {
        'id': entity_id,
        'type': 'Curve',
        'curveType': {
            'type': 'Property',
            'value': CURVE_TYPES[data['Type']],
        },
        'xData': {
            'type': 'Property',
            'value': list(x_data),
            'unitCode': x_unit
        },
        'yData': {
            'type': 'Property',
            'value': list(y_data),
            'unitCode': y_unit
        },
        '@context': [
            'https://schema.lab.fiware.org/ld/context'
        ]
    }
    return data_model_dict


def json_ld_reservoir(data: dict, options: dict, network_name: str,
                      coordinate_system: CoordinateSystem) -> json:
    flow_units = options['FlowUnits']
    conversion_factors = get_unit_conversion_factors(flow_units)
    entity_id = 'urn:ngsi-ld:Reservoir:{}:{}'.format(
        network_name, data['Name'])
    coordinates = _coordinates_to_wgs84(data['Position'], coordinate_system)
    data_model_dict = {
        'id': entity_id,
        'type': 'Reservoir',
        'location': {
            'type': 'GeoProperty',
            'value': {
                'type': 'Point',
                'coordinates': coordinates
            }
        },
        'reservoirHead': {
            'type': 'Property',
            'value': data['Elevation'] * conversion_factors.Elevation,
            'unitCode': STANDARD_UNITS['Head']
        },
        'initialQuality': {
            'type': 'Property',
            'value': data[
                'InitQuality'] * conversion_factors.Concentration,
            'unitCode': STANDARD_UNITS['Concentration']
        },
        '@context': [
            # 'https://schema.lab.fiware.org/ld/context',
            'http://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld'
        ]
    }
    if data['SourceType']:
        data_model_dict['sourceCategory'] = {
            'type': 'Property',
            'value': 'xxx',
            'sourceType': {
                'type': 'Property',
                'value': SOURCE_TYPES[data['SourceType']],
            },
            'sourceQuality': {
                'type': 'Property',
                'value': data[
                    'SourceQuality'] * conversion_factors.Concentration,
                'unitCode': STANDARD_UNITS['Concentration']
            },
            'sourcePattern': {
                'type': 'Relationship',
                'object': 'urn:ngsi-ld:Pattern:{}:{}'.format(
                    network_name, data['SourcePatternName'])
            }
        }
    return data_model_dict


def json_ld_junction(data: dict, options: dict, network_name: str,
                     coordinate_system: CoordinateSystem) -> json:
    flow_units = options['FlowUnits']
    conversion_factors = get_unit_conversion_factors(flow_units)
    entity_id = 'urn:ngsi-ld:Junction:{}:{}'.format(network_name, data['Name'])
    coordinates = _coordinates_to_wgs84(data['Position'], coordinate_system)
    data_model_dict = {
        'id': entity_id,
        'type': 'Junction',
        'location': {
            'type': 'GeoProperty',
            'value': {
                'type': 'Point',
                'coordinates': coordinates
            }
        },
        'elevation': {
            'type': 'Property',
            'value': data['Elevation'] * conversion_factors.Elevation,
            'unitCode': STANDARD_UNITS['Elevation']
        },
        'demandCategory': {
            'type': 'Property',
            'value': 'xxx',
            'baseDemand': {
                'type': 'Property',
                'value': data['BaseDemand'] * conversion_factors.Demand,
                'unitCode': STANDARD_UNITS['Demand']
            }
        },
        'initialQuality': {
            'type': 'Property',
            'value': data[
                'InitQuality'] * conversion_factors.Concentration,
            'unitCode': STANDARD_UNITS['Concentration']
        },
        'emitterCoefficient': {
            'type': 'Property',
            'value': data['Emitter'] * conversion_factors.EmitterCoeff,
            'unitCode': STANDARD_UNITS['EmitterCoeff']
        },
        '@context': [
            # 'https://schema.lab.fiware.org/ld/context',
            'http://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld'
        ]
    }
    if data['DemandPatternName']:
        data_model_dict['demandCategory']['demandPattern'] = {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:Pattern:{}:{}'.format(
                network_name, data['DemandPatternName'])
        }
    if data['SourceType']:
        data_model_dict['sourceCategory'] = {
            'type': 'Property',
            'value': 'xxx',
            'sourceType': {
                'type': 'Property',
                'value': SOURCE_TYPES[data['SourceType']],
            },
            'sourceQuality': {
                'type': 'Property',
                'value': data[
                    'SourceQuality'] * conversion_factors.Concentration,
                'unitCode': STANDARD_UNITS['Concentration']
            },
            'sourcePattern': {
                'type': 'Relationship',
                'object': 'urn:ngsi-ld:Pattern:{}:{}'.format(
                    network_name, data['SourcePatternName'])
            }
        }
    return data_model_dict


def json_ld_tank(data: dict, options: dict, network_name: str,
                 coordinate_system: CoordinateSystem) -> json:
    flow_units = options['FlowUnits']
    conversion_factors = get_unit_conversion_factors(flow_units)
    entity_id = 'urn:ngsi-ld:Tank:{}:{}'.format(network_name, data['Name'])
    coordinates = _coordinates_to_wgs84(data['Position'], coordinate_system)
    data_model_dict = {
        'id': entity_id,
        'type': 'Tank',
        'location': {
            'type': 'GeoProperty',
            'value': {
                'type': 'Point',
                'coordinates': coordinates
            }
        },
        'elevation': {
            'type': 'Property',
            'value': data['Elevation'] * conversion_factors.Elevation,
            'unitCode': STANDARD_UNITS['Elevation']
        },
        'initLevel': {
            'type': 'Property',
            'value': data['InitLevel'] * conversion_factors.Head,
            'unitCode': STANDARD_UNITS['Head']
        },
        "minLevel": {
            "type": "Property",
            "value": data['MinLevel'] * conversion_factors.Head,
            "unitCode": STANDARD_UNITS['Head']
        },
        "maxLevel": {
            "type": "Property",
            "value": data['MaxLevel'] * conversion_factors.Head,
            "unitCode": STANDARD_UNITS['Head']
        },
        "minVolume": {
            "type": "Property",
            "value": data['MinVolume'] * conversion_factors.Volume,
            "unitCode": STANDARD_UNITS['Volume']
        },
        "nominalDiameter": {
            "type": "Property",
            "value": data['Diameter'] * conversion_factors.DiameterTanks,
            "unitCode": STANDARD_UNITS['DiameterTanks']
        },
        'initialQuality': {
            'type': 'Property',
            'value': data[
                'InitQuality'] * conversion_factors.Concentration,
            'unitCode': STANDARD_UNITS['Concentration']
        },
        'mixingModel': {
            'type': 'Property',
            'value': MIXING_MODELS[data['MixModel']]
        },
        'mixingFraction': {
            'type': 'Property',
            'value': data['MixFraction'],
            'unitCode': 'C62'
        },
        'bulkReactionCoefficient': {
            'type': 'Property',
            'value': data['KBulk'] * conversion_factors.ReactionCoeffBulk,
            'unitCode': STANDARD_UNITS['ReactionCoeffBulk']
        },
        '@context': [
            # 'https://schema.lab.fiware.org/ld/context',
            'http://uri.etsi.org/ngsi-ld/v1/ngsi-ld-core-context.jsonld'
        ]
    }
    if data['VolumeCurveIndex'] != 0:
        data_model_dict['volumeCurve'] = {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:Curve:{}:{}'.format(
                network_name, data['VolumeCurveName'])
        }
    if data['SourceType']:
        data_model_dict['sourceCategory'] = {
            'type': 'Property',
            'value': 'xxx',
            'sourceType': {
                'type': 'Property',
                'value': SOURCE_TYPES[data['SourceType']],
            },
            'sourceQuality': {
                'type': 'Property',
                'value': data[
                    'SourceQuality'] * conversion_factors.Concentration,
                'unitCode': STANDARD_UNITS['Concentration']
            },
            'sourcePattern': {
                'type': 'Relationship',
                'object': 'urn:ngsi-ld:Pattern:{}:{}'.format(
                    network_name, data['SourcePatternName'])
            }
        }
    # print('\nTank data dict (original) =', data)
    # print('Tank ngsi-ld data model (posted) =', data_model_dict)
    return data_model_dict


def json_ld_pipe(data: dict, options: dict, network_name: str,
                 coordinate_system: CoordinateSystem) -> json:
    flow_units = options['FlowUnits']
    conversion_factors = get_unit_conversion_factors(flow_units)
    headloss_type = options['HeadLossFormula']
    if headloss_type == 1:
        roughness_conversion = conversion_factors.RoughnessCoeffDW
        roughness_units = STANDARD_UNITS['RoughnessCoeffDW']
    else:
        roughness_conversion = conversion_factors.RoughnessCoeffOther
        roughness_units = STANDARD_UNITS['RoughnessCoeffOther']
    wall_order = options['WallOrder']
    if wall_order == 0:
        wall_coeff_conversion = conversion_factors.ReactionCoeffWall0Order
        wall_coeff_units = STANDARD_UNITS['ReactionCoeffWall0Order']
    else:
        wall_coeff_conversion = conversion_factors.ReactionCoeffWall1Order
        wall_coeff_units = STANDARD_UNITS['ReactionCoeffWall1Order']

    entity_id = 'urn:ngsi-ld:Pipe:{}:{}'.format(network_name, data['Name'])
    data_model_dict = {
        'id': entity_id,
        'type': 'Pipe',
        'initialStatus': {
            'type': 'Property',
            'value': STATUSES[data['InitStatus']]
            },
        'length': {
            'type': 'Property',
            'value': data['Length'] * conversion_factors.Length,
            'unitCode': STANDARD_UNITS['Length']
            },
        'diameter': {
            'type': 'Property',
            'value': data['Diameter'] * conversion_factors.DiameterPipes,
            'unitCode': STANDARD_UNITS['DiameterPipes']
            },
        'wallCoeff': {
            'type': 'Property',
            'value': data['KWall'] * wall_coeff_conversion,
            'unitCode': wall_coeff_units
            },
        'bulkCoeff': {
            'type': 'Property',
            'value': data[
                'KBulk'] * conversion_factors.ReactionCoeffBulk,
            'unitCode': STANDARD_UNITS['ReactionCoeffBulk']
            },
        'roughness': {
            'type': 'Property',
            'value': data['Roughness'] * roughness_conversion,
            'unitCode': roughness_units
            },
        'minorLoss': {
            'type': 'Property',
            'value': data[
                'MinorLossCoeff'] * conversion_factors.MinorLossCoeff,
            'unitCode': STANDARD_UNITS['MinorLossCoeff']
            },
        'startsAt': {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:{}:{}:{}'.format(
                NODE_TYPES[data['StartNodeType']], network_name,
                data['StartNodeID']),
            },
        'endsAt': {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:{}:{}:{}'.format(
                NODE_TYPES[data['EndNodeType']], network_name,
                data['EndNodeID']),
            },
        '@context': [
            'https://schema.lab.fiware.org/ld/context'
        ]
    }
    return data_model_dict


def json_ld_pump(data: dict, options: dict, network_name: str,
                 coordinate_system: CoordinateSystem) -> json:
    flow_units = options['FlowUnits']
    conversion_factors = get_unit_conversion_factors(flow_units)
    entity_id = 'urn:ngsi-ld:Pump:{}:{}'.format(network_name, data['Name'])
    data_model_dict = {
        'id': entity_id,
        'type': 'Pump',
        'initialStatus': {
            'type': 'Property',
            'value': STATUSES[data['InitStatus']]
            },
        'speed': {
            'type': 'Property',
            'value': data['InitSetting'],
            'unitCode': 'C62'
            },
        'startsAt': {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:{}:{}:{}'.format(
                NODE_TYPES[data['StartNodeType']], network_name,
                data['StartNodeID'])
            },
        'endsAt': {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:{}:{}:{}'.format(
                NODE_TYPES[data['EndNodeType']], network_name,
                data['EndNodeID'])
            },
        'energyPrice': {
            'type': 'Property',
            'value': data['ECost'],
            'unitCode': 'C62'
            },
        '@context': [
            'https://schema.lab.fiware.org/ld/context'
        ]
    }
    if data['PowerRating'] > 0:
        data_model_dict['power'] = {
            'type': 'Property',
            'value': data['PowerRating'] * conversion_factors.Power,
            'unitCode': STANDARD_UNITS['Power']
        }
    if data['PatternName']:
        data_model_dict['pumpPattern'] = {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:Pattern:{}:{}'.format(
                network_name, data['PatternName'])
        }
    if data['HCurveName']:
        data_model_dict['pumpCurve'] = {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:Curve:{}:{}'.format(
                network_name, data['HCurveName'])
        }
    if data['ECurveName']:
        data_model_dict['efficCurve'] = {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:Curve:{}:{}'.format(
                network_name, data['ECurveName'])
        }
    if data['EPatternName']:
        data_model_dict['energyPattern'] = {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:Pattern:{}:{}'.format(
                network_name, data['EPatternName'])
        }
    return data_model_dict


def json_ld_valve(data: dict, options: dict, network_name: str,
                  coordinate_system: CoordinateSystem) -> json:
    flow_units = options['FlowUnits']
    conversion_factors = get_unit_conversion_factors(flow_units)
    if data['LinkType'] <= 5:
        setting_value = data['InitSetting'] * conversion_factors.Pressure
        setting_units = STANDARD_UNITS['Pressure']
    elif data['LinkType'] == 6:
        setting_value = data['InitSetting'] * conversion_factors.Flow
        setting_units = STANDARD_UNITS['Flow']
    else:
        setting_value = data['InitSetting']
        setting_units = 'C62'
    entity_id = 'urn:ngsi-ld:Valve:{}:{}'.format(network_name, data['Name'])
    data_model_dict = {
        'id': entity_id,
        'type': 'Valve',
        'initialStatus': {
            'type': 'Property',
            'value': STATUSES[data['InitStatus']]
            },
        'diameter': {
            'type': 'Property',
            'value': data['Diameter'] * conversion_factors.DiameterPipes,
            'unitCode': STANDARD_UNITS['DiameterPipes']
            },
        'valveType': {
            'type': 'Property',
            'value': VALVE_TYPES[data['LinkType']]
            },
        'setting': {
            'type': 'Property',
            'value': setting_value,
            'unitCode': setting_units
            },
        'minorLoss': {
            'type': 'Property',
            'value': data[
                'MinorLossCoeff'] * conversion_factors.MinorLossCoeff,
            'unitCode': STANDARD_UNITS['MinorLossCoeff']
            },
        'startsAt': {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:{}:{}:{}'.format(
                NODE_TYPES[data['StartNodeType']], network_name,
                data['StartNodeID']),
            },
        'endsAt': {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:{}:{}:{}'.format(
                NODE_TYPES[data['EndNodeType']], network_name,
                data['EndNodeID']),
            },
        '@context': [
            'https://schema.lab.fiware.org/ld/context'
        ]
    }
    if data['LinkType'] == 8:
        data_model_dict['valveCurve'] = {
            'type': 'Relationship',
            'object': 'urn:ngsi-ld:Curve:{}:{}'.format(
                network_name, setting_value)
        }
    return data_model_dict
