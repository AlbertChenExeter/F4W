from typing import NamedTuple, Union
import json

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


FLOW_UNITS = {
    0: 'CFS',            # EPANET CFS (Cubic feet per second)
    1: 'GPM',              # EPANET GPM (Gallons per minute)
    2: 'MGD',          # EPANET MGD (Million gallons per day)
    3: 'IMGD',         # EPANET IMGD (Imperial million gallons per day)
    4: 'AFD',         # EPANET AFD (Acre-feet per day)
    5: 'LPS',         # EPANET LPS (Liters per second)
    6: 'LPM',         # EPANET LPM (Liters per minute)
    7: 'MLD',         # EPANET MLD (Million liters per day)
    8: 'CMH',         # EPANET CMH (Cubic meters per hour)
    9: 'CMD',         # EPANET CMD (Cubic meters per day)
}


STANDARD_UNITS = {
    'Concentration': 'M1',              # mg/l
    'Demand': 'G52',                    # 
    'DiameterPipes': 'MMT',             # mm
    'DiameterTanks': 'MTR',             # meters
    'Efficiency': 'P1',                 # percent
    'Elevation': 'MTR',                 # meters
    'EmitterCoeff': 'G52',              # Currently m3/d. Should be m2/d (demand units divided by one unit of pressure drop, i.e. m^3/d/m), but no CEFACT code for this
    'Energy': 'KWH',                    # kWh
    'Flow': 'G52',                      # 
    'Frictionfactor': 'C62',            # unitless
    'Head': 'MTR',                      # meters
    'Length': 'MTR',                    # meters
    'MinorLossCoeff': 'C62',            # unitless
    'Power': 'KWT',                     # kW
    'Pressure': 'MTR',                  # meters
    'ReactionCoeffBulk': 'xxx',         # 
    'ReactionCoeffWall0Order': 'xxx',   # 
    'ReactionCoeffWall1Order': 'xxx',   # 
    'RoughnessCoeffDW': 'MMT',          # mm
    'RoughnessCoeffOther': 'C62',       # unitless
    'SourceMassInjection': 'xxx',       # 
    'Velocity': 'MTS',                  # m/s
    'Volume': 'MTQ',                    # m
    'WaterAge': 'HUR',                  # hours
}


def metric(flow_units_int: int):
    if flow_units_int >= 6:
        return True
    return False


def get_unit_conversion_factors(flow_units_int):
    if flow_units_int < 1 | flow_units_int > 10:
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
        reaction_coeff_wall_0order = 'mass/sq-m/day'
        reaction_coeff_wall_1order = 'm/day'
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
        reaction_coeff_wall_0order = 'mass/sq-ft/day'
        reaction_coeff_wall_1order = 'ft/day'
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


def json_ld_pattern(data: dict) -> json:
    entity_id = 'urn:ngsi-ld:Pattern:{}'.format(data['Name'])
    data_model_dict = {
        'id': entity_id,
        'type': 'Pattern',
        'multipliers': {
            'type': 'Property',
            'value': data['Values'],
            'unitCode': 'C62'   # C62 = no unit
            },
        '@context': ['https://schema.lab.fiware.org/ld/context']
    }
    return json.dumps(data_model_dict)


def json_ld_curve(data: dict) -> json:
    entity_id = 'urn:ngsi-ld:Curve:{}'.format(data['Name'])
    data_model_dict = {
        'id': entity_id,
        'type': 'Curve',
        'curveType': {
            'type': 'Property',
            'value': data['Type'],
        },
        'xData': {
            'type': 'Property',
            'value': data['XValues'],
            'unitCode': 'C62'   # C62 = no unit
        },
        'yData': {
            'type': 'Property',
            'value': data['YValues'],
            'unitCode': 'C62'   # C62 = no unit
        },
        '@context': ['https://schema.lab.fiware.org/ld/context']
    }
    return json.dumps(data_model_dict)


def json_ld_reservoir(data: dict, flow_units: int) -> json:
    conversion_factors = get_unit_conversion_factors(flow_units)
    entity_id = 'urn:ngsi-ld:Curve:{}'.format(data['Name'])
    data_model_dict = {
        'id': entity_id,
        'type': 'Reservoir',
        'location': {
            'type': 'GeoProperty',
            'coordinates': data['Position'],
        },
        'reservoirHead': {
            'type': 'Property',
            'value': data['Elevation'] * conversion_factors.Elevation,
            'unitCode': STANDARD_UNITS['Head']
        },
        '@context': ['https://schema.lab.fiware.org/ld/context']
    }
    if data['SourceType']:
        data_model_dict['initialQuality'] = {
            'type': 'Property',
            'value': data['InitQuality'] * conversion_factors.Concentration,
            'unitCode': STANDARD_UNITS['Concentration']
        }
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
                'object': 'urn:ngsi-ld:Pattern:{}'.format(
                    data['SourcePattern'])
            }
        }
    return json.dumps(data_model_dict)
