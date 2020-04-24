import pytest
import epanet.toolkit as en

import epanet_project_reader as epr


def test_get_times_with_non_zero_pattern_start(capsys):
    # If a project is supplied from an .inp that has a pattern with a non-zero
    # start time
    inp_file = './test_inputs/test_non_zero_pattern_start.inp'
    rpt_file = './outputs/test.rpt'
    out_file = ''
    proj = en.createproject()
    en.open(proj, inp_file, rpt_file, out_file)
    # Then when the times are extracted
    times = epr.get_times(proj)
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


def test_get_times_with_zero_pattern_start(capsys):
    # If a project is supplied from an .inp that has a pattern with a non-zero
    # start time
    inp_file = './test_inputs/test_zero_pattern_start.inp'
    rpt_file = './outputs/test.rpt'
    out_file = ''
    proj = en.createproject()
    en.open(proj, inp_file, rpt_file, out_file)
    # Then when the times are extracted
    times = epr.get_times(proj)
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


def test_get_options():
    # If a project is supplied from an .inp
    inp_file = './test_inputs/test_zero_pattern_start.inp'
    rpt_file = './outputs/test.rpt'
    out_file = ''
    proj = en.createproject()
    en.open(proj, inp_file, rpt_file, out_file)
    # Then when the options are extracted
    options = epr.get_options(proj)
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
        'TraceNodeIndex': 0
    }


def test_get_component_count():
    # If a project is supplied from an .inp
    inp_file = './test_inputs/test_zero_pattern_start.inp'
    rpt_file = './outputs/test.rpt'
    out_file = ''
    proj = en.createproject()
    en.open(proj, inp_file, rpt_file, out_file)
    # Then when the components are counted
    count = epr.get_component_count(proj)
    # The numbers returned should match those in the .inp file
    assert count.Nodes == 10
    assert count.Links == 10
    assert count.Patterns == 2
    assert count.Curves == 2
    assert count.Controls == 0
    assert count.Rules == 0


def test_get_pattern_data():
    # If a project is supplied from an .inp
    inp_file = './test_inputs/test_zero_pattern_start.inp'
    rpt_file = './outputs/test.rpt'
    out_file = ''
    proj = en.createproject()
    en.open(proj, inp_file, rpt_file, out_file)
    # Then when the pattern with index '2' is extracted
    index = 2
    pattern = epr.get_pattern_data(proj, index)
    # The data for this pattern should match that in the .inp file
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
        assert epr.get_pattern_data(proj, index_invalid)


def test_get_curve_data():
    # If a project is supplied from an .inp
    inp_file = './test_inputs/test_zero_pattern_start.inp'
    rpt_file = './outputs/test.rpt'
    out_file = ''
    proj = en.createproject()
    en.open(proj, inp_file, rpt_file, out_file)
    # Then when the curve with index '2' is extracted
    index = 2
    pattern = epr.get_curve_data(proj, index)
    # The data for this curve should match that in the .inp file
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
        assert epr.get_curve_data(proj, index_invalid)


def test_get_node_junction_data():
    # If a project is supplied from an .inp
    inp_file = './test_inputs/test_zero_pattern_start.inp'
    rpt_file = './outputs/test.rpt'
    out_file = ''
    proj = en.createproject()
    en.open(proj, inp_file, rpt_file, out_file)
    # Then when the junction with index '1' and a 'mass' source is extracted
    index = 1
    junction = epr.get_node_junction_data(proj, index)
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
    assert junction['DemandPatternName'] == 'pattern_def'
    assert junction['Emitter'] == 5
    # And if a the function is called with an invalid junction index, an
    # exception should be raised
    index_invalid = 100
    with pytest.raises(Exception):
        assert epr.get_node_junction_data(proj, index_invalid)
