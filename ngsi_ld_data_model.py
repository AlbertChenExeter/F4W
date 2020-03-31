from typing import NamedTuple

Units = NamedTuple('Units', [
    ('Concentration', str),
    ('Demand', str),
    ('DiameterPipes', str),
    ('DiameterTanks', str),
    ('Efficiency', str),
    ('Elevation', str),
    ('EmitterCoeff', str),
    ('Energy', str),
    ('Flow', str),
    ('Frictionfactor', str),
    ('Head', str),
    ('Length', str),
    ('MinorLossCoeff', str),
    ('Power', str),
    ('Pressure', str),
    ('ReactionCoeffBulk', str),
    ('ReactionCoeffWall0Order', str),
    ('ReactionCoeffWall1Order', str),
    ('RoughnessCoeffDW', str),,
    ('RoughnessCoeffOther', str),
    ('SourceMassInjection', str),
    ('Velocity', str),
    ('Volume', str),
    ('WaterAge', str)
])


def metric(flow_units_int: int):
    if flow_units_int >= 6:
        return True
    return false


def flow_units_name(flow_units_int: int):
    units = {
        1: 'CFS',
        2: 'GPM',
        3: 'MGD',
        4: 'IMGD',
        5: 'AFD',
        6: 'LPS',
        7: 'LPM',
        8: 'MLD',
        9: 'CMH',
        10: 'CMD'
    }
    units_name = units.get(flow_units_int)
    if units_name:
        return units_name
    raise ValueError(
        'Error: Invalid flow units')


def get_model_units(flow_units_int):
    if flow_units_int < 1 | flow_units_int > 10:
        raise ValueError(
            'Error: Invalid flow units')
    if metric(flow_units_int):
        diameter_pipes = 'mm'
        diameter_tanks = 'm'
        elevation = 'm'
        head = 'm'
        length = 'm',
        power = 'kW'
        pressure = 'm'
        reaction_coeff_wall_0order = 'mass/sq-m/day'
        reaction_coeff_wall_1order = 'm/day'
        roughness_coeff_dw = 'mm'
        velocity = 'm/s'
        volume = 'm3'
    else:
        diameter_pipes = 'inches'
        diameter_tanks = 'feet'
        elevation = 'feet'
        head = 'feet'
        length = 'feet',
        power = 'hp'
        pressure = 'psi'
        reaction_coeff_wall_0order = 'mass/sq-ft/day'
        reaction_coeff_wall_1order = 'ft/day'
        roughness_coeff_dw = 'millifeet'
        velocity = 'ft/s'
        volume = 'ft3'

    return Units(
        'Concentration'='mg/l or ug/l',
        'Demand'=flow_units_name(flow_units_int),
        'DiameterPipes'=diameter_pipes,
        'DiameterTanks'=diameter_tanks,
        'Efficiency'='percent',
        'Elevation'=elevation,
        'EmitterCoeff'=flow_units_name(flow_units_int),
        'Energy'='kWh',
        'Flow'=flow_units_name(flow_units_int),
        'Frictionfactor'='unitless',
        'Head'=head,
        'Length'=length,
        'MinorLossCoeff'='unitless',
        'Power'=power,
        'Pressure'=pressure,
        'ReactionCoeffBulk'='1/day',
        'ReactionCoeffWall0Order'=reaction_coeff_wall_0order,
        'ReactionCoeffWall1Order'=reaction_coeff_wall_1order,
        'RoughnessCoeffDW'=roughness_coeff_dw,
        'RoughnessCoeffOther'='unitless',
        'SourceMassInjection'='mass/minute',
        'Velocity'=velocity,
        'Volume'=volume,
        'WaterAge'='hours'
    )
