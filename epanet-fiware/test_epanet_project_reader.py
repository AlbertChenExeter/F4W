import pytest
from math import pi
import epanet.toolkit as en

import epanet_project_reader as epr


@pytest.fixture
def proj_non_zero_pattern_start():
    inp_file = './test_inputs/test_non_zero_pattern_start.inp'
    rpt_file = './outputs/test.rpt'
    out_file = ''
    proj = en.createproject()
    en.open(proj, inp_file, rpt_file, out_file)
    return proj


@pytest.fixture
def proj_zero_pattern_start():
    inp_file = './test_inputs/test_zero_pattern_start.inp'
    rpt_file = './outputs/test.rpt'
    out_file = ''
    proj = en.createproject()
    en.open(proj, inp_file, rpt_file, out_file)
    return proj


def test_get_times_with_non_zero_pattern_start(
        capsys, proj_non_zero_pattern_start):
    # If a project is supplied from an .inp that has a pattern with a non-zero
    # start time
    # Then when the times are extracted
    times = epr.get_times(proj_non_zero_pattern_start)
    # An appropriate warning should be printed
    out, err = capsys.readouterr()
    assert 'WARNING: Pattern start time is non-zero' in out
    # And the times extracted should match those in the .inp file
    assert times == {
        'Duration': 24 * 60 * 60,
        'HydraulicStep': 60 * 60,
        'QualityStep': 5 * 60,
        'PatternStart': 60 * 60,
        'ReportStep': 60 * 60,
        'ReportStart': 0,
        'RuleStep': 60 * 60,
        'Statistic': 0,
        'StartTime': 2 * 60 * 60
    }


def test_get_times_with_zero_pattern_start(capsys, proj_zero_pattern_start):
    # If a project is supplied from an .inp that has a pattern with a non-zero
    # start time
    # Then when the times are extracted
    times = epr.get_times(proj_zero_pattern_start)
    # No warning about patterns should be printed
    out, err = capsys.readouterr()
    assert 'WARNING: Pattern start time is non-zero' not in out
    # And the times extracted should match those in the .inp file
    assert times == {
        'Duration': 24 * 60 * 60,
        'HydraulicStep': 60 * 60,
        'QualityStep': 5 * 60,
        'PatternStart': 0,
        'ReportStep': 60 * 60,
        'ReportStart': 0,
        'RuleStep': 60 * 60,
        'Statistic': 0,
        'StartTime': 2 * 60 * 60
    }


def test_get_options(proj_zero_pattern_start):
    # If a project is supplied from an .inp
    # Then when the options are extracted
    options = epr.get_options(proj_zero_pattern_start)
    # The options extracted should match those in the .inp file
    assert options == {
        'FlowUnits': 9,
        'Trials': 40,
        'Accuracy': 0.001,
        'Tolerance': 0.01,
        'EmitterExponent': 0.5,
        'GlobalDemandMultiplier': 1,
        'HeadError': 0,
        'FlowChange': 0,
        'HeadLossFormula': 0,
        'GlobalEfficiency': 75,
        'GlobalEnergyPrice': 0,
        'GlobalEnergyPatternIndex': 0,
        'DemandCharge': 0,
        'SpecificGravity': 1,
        'SpecificViscosity': 1,
        'Unbalanced': 10,
        'CheckFreq': 2,
        'MaxCheck': 10,
        'DampLimit': 0,
        'SpecificDiffusivity': 1,
        'BulkOrder': 1,
        'WallOrder': 1,
        'TankOrder': 1,
        'ConcenLimit': 0,
        'QualityType': 1,
        'ChemName': 'Chlorine',
        'ChemUnits': 'mg/L',
        'TraceNodeIndex': 0,
        'TraceNodeID': ''
    }


def test_get_component_count(proj_zero_pattern_start):
    # If a project is supplied from an .inp
    # Then when the components are counted
    count = epr.get_component_count(proj_zero_pattern_start)
    # The numbers returned should match those in the .inp file
    assert count.Nodes == 10
    assert count.Links == 10
    assert count.Patterns == 2
    assert count.Curves == 2
    assert count.Controls == 0
    assert count.Rules == 0


def test_get_pattern_data(proj_zero_pattern_start):
    # If a project is supplied from an .inp with 2 patterns
    # Then when the pattern with index '2' is extracted
    index = 2
    pattern = epr.get_pattern_data(proj_zero_pattern_start, index)
    # The data for this pattern should match that of the last pattern in the
    # .inp file
    expected_values = [
        1.0, 1.2, 1.4, 1.6, 1.4, 1.2, 1.0, 0.8, 0.6, 0.4, 0.6, 0.8]
    assert pattern['Name'] == 'pattern_def'
    assert pattern['Length'] == len(expected_values)
    assert pattern['Values'] == expected_values
    assert pattern['PatternStep'] == 2 * 60 * 60
    # And if a the function is called with an invalid pattern index, an
    # exception should be raised
    index_invalid = 3
    with pytest.raises(Exception):
        assert epr.get_pattern_data(proj_zero_pattern_start, index_invalid)


def test_get_curve_data(proj_zero_pattern_start):
    # If a project is supplied from an .inp with 2 curves
    # Then when the curve with index '2' is extracted
    index = 2
    pattern = epr.get_curve_data(proj_zero_pattern_start, index)
    # The data for this curve should match that of the last curve in the .inp
    # file
    expected_x = [10]
    expected_y = [20]
    assert pattern['Name'] == 'curve_gpv'
    assert pattern['Length'] == len(expected_x)
    assert pattern['XValues'] == expected_x
    assert pattern['YValues'] == expected_y
    assert pattern['Type'] == 3
    # And if a the function is called with an invalid curve index, an
    # exception should be raised
    index_invalid = 3
    with pytest.raises(Exception):
        assert epr.get_curve_data(proj_zero_pattern_start, index_invalid)


def test_get_node_junction_data_with_mass_source(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which node 1 is a 'mass' source
    # Then when the junction with index '1' is extracted
    index = 1
    junction = epr.get_node_junction_data(proj_zero_pattern_start, index)
    # The data for this junction should match that in the .inp file
    assert junction['Name'] == 'J0'
    assert junction['Position'] == [50.00, 70.00]
    assert round(junction['Elevation'], 4) == 710
    assert junction['InitQuality'] == 0.1
    assert junction['SourceQuality'] == 10
    assert junction['SourcePattern'] is None
    assert junction['SourcePatternName'] is None
    assert junction['SourceType'] == 1
    assert junction['BaseDemand'] == 5
    assert junction['DemandPattern'] == 1
    assert junction['DemandPatternName'] == 'pattern1'
    assert junction['Emitter'] == 5
    # And if a the function is called with an invalid junction index, an
    # exception should be raised
    index_invalid = 100
    with pytest.raises(Exception):
        assert epr.get_node_junction_data(
            proj_zero_pattern_start, index_invalid)


def test_get_node_junction_data_with_setpoint_source(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which node 2 is a 'setpoint'
    # source
    # Then when the junction with index '2' is extracted
    index = 2
    junction = epr.get_node_junction_data(proj_zero_pattern_start, index)
    # The source data for this junction should match that in the .inp file
    assert junction['SourceQuality'] == 15
    assert junction['SourcePattern'] is None
    assert junction['SourcePatternName'] is None
    assert junction['SourceType'] == 2


def test_get_node_junction_data_with_flowpaced_source(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which node 3 is a 'flowpaced'
    # source
    # Then when the junction with index '3' is extracted
    index = 3
    junction = epr.get_node_junction_data(proj_zero_pattern_start, index)
    # The source data for this junction should match that in the .inp file
    assert junction['SourceQuality'] == 20
    assert junction['SourcePattern'] is None
    assert junction['SourcePatternName'] is None
    assert junction['SourceType'] == 3


def test_get_node_reservoir_data_with_concen_source(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which node 9 is a reservoir and
    # a 'concen' source
    # Then when the reservoir with index '9' is extracted
    index = 9
    reservoir = epr.get_node_junction_data(proj_zero_pattern_start, index)
    # The data for this junction should match that in the .inp file
    assert reservoir['Name'] == 'R1'
    assert reservoir['Position'] == [20, 70]
    assert reservoir['Elevation'] == 800
    assert reservoir['InitQuality'] == 0.9
    assert reservoir['SourceQuality'] == 5
    assert reservoir['SourcePattern'] == 1
    assert reservoir['SourcePatternName'] == 'pattern1'
    assert reservoir['SourceType'] == 0


def test_get_node_tank_data(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which node 10 is a tank
    # Then when the tank with index '10' is extracted
    index = 10
    tank = epr.get_node_tank_data(proj_zero_pattern_start, index)
    # The data for this junction should match that in the .inp file
    assert tank['Name'] == 'T1'
    assert tank['Position'] == [30, 70]
    assert tank['Elevation'] == 850
    assert tank['InitQuality'] == 1
    assert tank['SourceQuality'] is None
    assert tank['SourcePattern'] is None
    assert tank['SourcePatternName'] is None
    assert tank['SourceType'] is None
    assert round(tank['InitLevel'], 4) == 120
    assert tank['MinLevel'] == 100
    assert tank['MaxLevel'] == 150
    assert tank['Diameter'] == 50.5
    assert tank['VolumeCurveIndex'] == 0
    assert tank['VolumeCurveName'] is None
    assert tank['CanOverflow'] == 0
    assert tank['KBulk'] == -0.5
    # And the the min tank volume should match that calculated from the
    # diameter and min level, since a zero value in the inp file is not used
    # and there is no volume curve
    diameter = tank['Diameter']
    min_level = tank['MinLevel']
    expected_min_volume = min_level * pi * (diameter / 2) ** 2
    assert round(tank['MinVolume'], 2) == round(expected_min_volume, 2)
    # And the the init tank volume should match that calculated from the
    # diameter and init level since there is no volume curve
    init_level = tank['InitLevel']
    expected_init_volume = init_level * pi * (diameter / 2) ** 2
    assert round(tank['InitVolume'], 2) == round(expected_init_volume, 2)
    # And the the max tank volume should match that calculated from the
    # diameter and max level since there is no volume curve
    max_level = tank['MaxLevel']
    expected_max_volume = max_level * pi * (diameter / 2) ** 2
    assert round(tank['MaxVolume'], 2) == round(expected_max_volume, 2)
    # And the mix model should be 0 (the default) because none is specified
    assert tank['MixModel'] == 0
    # And the mix fraction should be 1 because a complete mix model is used
    assert tank['MixFraction'] == 1
    # And the mix zone volume should equal the total tank volume because a
    # complete mix model is used
    assert round(tank['MixZoneVolume'], 2) == round(expected_max_volume, 2)


def test_get_link_pipe_data_with_open_pipe(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which link 1 is a pipe with an
    # 'open' status
    # Then when the pipe with index '1' is extracted
    index = 1
    pipe = epr.get_link_pipe_data(proj_zero_pattern_start, index)
    # The data for this pipe should match that in the .inp file
    assert pipe['Name'] == 'P1'
    assert pipe['StartNodeIndex'] == 9
    assert pipe['EndNodeIndex'] == 1
    assert pipe['StartNodeID'] == 'R1'
    assert pipe['EndNodeID'] == 'J0'
    assert pipe['StartNodeType'] == 1
    assert pipe['EndNodeType'] == 0
    assert pipe['InitStatus'] == 1
    assert pipe['KBulk'] == -0.5
    assert pipe['KWall'] == -1
    assert pipe['Length'] == 10530
    assert pipe['Diameter'] == 18
    assert pipe['Roughness'] == 100
    assert round(pipe['MinorLossCoeff'], 4) == 0.01
    assert pipe['LinkType'] == 1
    assert pipe['VerticesX'] == [1, 2]
    assert pipe['VerticesY'] == [2, 3]


def test_get_link_pipe_data_with_closed_pipe(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which link 3 is a pipe with an
    # 'closed' status
    # Then when the pipe with index '3' is extracted
    index = 3
    pipe = epr.get_link_pipe_data(proj_zero_pattern_start, index)
    # Then the status of this pipe should be '0' (closed)
    assert pipe['InitStatus'] == 0


def test_get_link_pipe_data_with_cv_pipe(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which link 2 is a pipe with a
    # 'CV' type
    # Then when the pipe with index '2' is extracted
    index = 2
    pipe = epr.get_link_pipe_data(proj_zero_pattern_start, index)
    # Then the type of this pipe should be '0' (CV)
    assert pipe['LinkType'] == 0


def test_get_link_valve_data_with_prv(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which link 5 is a PRV
    # Then when the valve with index '5' is extracted
    index = 5
    valve = epr.get_link_valve_data(proj_zero_pattern_start, index)
    # The data for this valve should match that in the .inp file
    assert valve['Name'] == 'prv'
    assert valve['StartNodeIndex'] == 1
    assert valve['EndNodeIndex'] == 2
    assert valve['StartNodeID'] == 'J0'
    assert valve['EndNodeID'] == 'J1'
    assert valve['StartNodeType'] == 0
    assert valve['EndNodeType'] == 0
    assert valve['InitStatus'] == 1
    assert valve['Diameter'] == 11
    assert round(valve['MinorLossCoeff'], 4) == 0
    assert valve['InitSetting'] == 10
    assert valve['LinkType'] == 3
    assert valve['VerticesX'] is None
    assert valve['VerticesY'] is None


def test_get_link_valve_data_with_psv(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which link 6 is a PSV
    # Then when the valve with index '6' is extracted
    index = 6
    valve = epr.get_link_valve_data(proj_zero_pattern_start, index)
    # Then the type of this valve should be '4' (PSV)
    assert valve['LinkType'] == 4


def test_get_link_valve_data_with_pbv(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which link 7 is a PBV
    # Then when the valve with index '7' is extracted
    index = 7
    valve = epr.get_link_valve_data(proj_zero_pattern_start, index)
    # Then the type of this valve should be '5' (PBV)
    assert valve['LinkType'] == 5


def test_get_link_valve_data_with_fcv(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which link 8 is a FCV
    # Then when the valve with index '8' is extracted
    index = 8
    valve = epr.get_link_valve_data(proj_zero_pattern_start, index)
    print('\n\nvalve = \n{}\n\n'.format(valve))
    # Then the type of this valve should be '6' (FCV)
    assert valve['LinkType'] == 6


def test_get_link_valve_data_with_tcv(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which link 9 is a TCV
    # Then when the valve with index '9' is extracted
    index = 9
    valve = epr.get_link_valve_data(proj_zero_pattern_start, index)
    print('\n\nvalve = \n{}\n\n'.format(valve))
    # Then the type of this valve should be '7' (TCV)
    assert valve['LinkType'] == 7


def test_get_link_valve_data_with_gpv(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which link 10 is a GPV
    # Then when the valve with index '10' is extracted
    index = 10
    valve = epr.get_link_valve_data(proj_zero_pattern_start, index)
    print('\n\nvalve = \n{}\n\n'.format(valve))
    # Then the type of this valve should be '8' (GPV)
    assert valve['LinkType'] == 8
    # And the setting should be curve index '2' ('curve_gpv)
    assert valve['InitSetting'] == 2


def test_get_link_pump_data(proj_zero_pattern_start):
    # If a project is supplied from an .inp in which link 4 is a pump
    # Then when the pump with index '4' is extracted
    index = 4
    pump = epr.get_link_pump_data(proj_zero_pattern_start, index)
    print('\n\npump = {}\n\n'.format(pump))
    # The data for this pump should match that in the .inp file
    assert pump['Name'] == 'pump1'
    assert pump['StartNodeIndex'] == 10
    assert pump['EndNodeIndex'] == 1
    assert pump['StartNodeID'] == 'T1'
    assert pump['EndNodeID'] == 'J0'
    assert pump['StartNodeType'] == 2
    assert pump['EndNodeType'] == 0
    assert pump['InitStatus'] == 1
    assert pump['InitSetting'] == 1
    assert pump['Pattern'] == 0
    assert pump['PatternName'] is None
    assert pump['PowerRating'] == 0
    assert pump['HCurveIndex'] == 1
    assert pump['HCurveName'] == 'curve_pump'
    assert pump['ECurveIndex'] == 0
    assert pump['ECurveName'] is None
    assert pump['ECost'] == 0
    assert pump['EPattern'] == 0
    assert pump['EPatternName'] is None
    assert pump['LinkType'] == 2
    assert pump['VerticesX'] == [1.1]
    assert pump['VerticesY'] == [2.2]
