import pytest
import matplotlib.pyplot as plt
import epanet.toolkit as en

import epanet_project_writer as epw
import epanet_simulation as es
from epanetmodel import EPAnetModel


@pytest.fixture
def dict_from_inp_with_gpv():
    network_name = 'name'
    inp_file = './test_inputs/test_zero_pattern_start.inp'
    model = EPAnetModel(network_name=network_name, filename=inp_file)
    inp_dict = model.epanet_model
    return inp_dict


@pytest.fixture
def dict_from_inp_without_gpv():
    network_name = 'name'
    inp_file = './test_inputs/test_without_gpv.inp'
    model = EPAnetModel(network_name=network_name, filename=inp_file)
    inp_dict = model.epanet_model
    return inp_dict


@pytest.fixture
def proj_from_inp_without_gpv():
    network_name = 'name'
    inp_file = './test_inputs/test_without_gpv.inp'
    model = EPAnetModel(network_name=network_name, filename=inp_file)
    inp_proj = model.inp_proj
    return inp_proj


def test_populate_project_with_gpv(dict_from_inp_with_gpv):
    # If a dict generated from an .inp file containing a GPV is supplied,
    # Then creating a new project is using this dict should result in an error,
    # since the EPANET toolkit is missig a function to set the head curve for
    # a GPV
    with pytest.raises(Exception) as e:
        assert epw.populate_project(
            dict_from_inp_with_gpv, rpt_file='outputs/test.rpt')
        assert 'ERROR: Model contains a general purpose valve' in str(e.value)


def test_populate_project_options(
        dict_from_inp_without_gpv, proj_from_inp_without_gpv):
    # If a dict generated from an .inp file without a GPV is supplied,
    # Then when a new project is generated using this dict
    proj_new = epw.populate_project(
        dict_from_inp_without_gpv, rpt_file='outputs/test.rpt')
    # The options of the new project should match those in a project
    # generated directly the .inp file
    proj_inp = proj_from_inp_without_gpv
    assert en.getflowunits(proj_new) == en.getflowunits(
        proj_inp)
    assert en.getoption(proj_new, en.TRIALS) == en.getoption(
        proj_inp, en.TRIALS)
    assert en.getoption(proj_new, en.ACCURACY) == en.getoption(
        proj_inp, en.ACCURACY)
    assert en.getoption(proj_new, en.TOLERANCE) == en.getoption(
        proj_inp, en.TOLERANCE)
    assert en.getoption(proj_new, en.EMITEXPON) == en.getoption(
        proj_inp, en.EMITEXPON)
    assert en.getoption(proj_new, en.DEMANDMULT) == en.getoption(
        proj_inp, en.DEMANDMULT)
    assert en.getoption(proj_new, en.HEADERROR) == en.getoption(
        proj_inp, en.HEADERROR)
    assert en.getoption(proj_new, en.FLOWCHANGE) == en.getoption(
        proj_inp, en.FLOWCHANGE)
    assert en.getoption(proj_new, en.HEADLOSSFORM) == en.getoption(
        proj_inp, en.HEADLOSSFORM)
    assert en.getoption(proj_new, en.GLOBALEFFIC) == en.getoption(
        proj_inp, en.GLOBALEFFIC)
    assert en.getoption(proj_new, en.GLOBALPRICE) == en.getoption(
        proj_inp, en.GLOBALPRICE)
    assert en.getoption(proj_new, en.GLOBALPATTERN) == en.getoption(
        proj_inp, en.GLOBALPATTERN)
    assert en.getoption(proj_new, en.DEMANDCHARGE) == en.getoption(
        proj_inp, en.DEMANDCHARGE)
    assert en.getoption(proj_new, en.SP_GRAVITY) == en.getoption(
        proj_inp, en.SP_GRAVITY)
    assert en.getoption(proj_new, en.SP_VISCOS) == en.getoption(
        proj_inp, en.SP_VISCOS)
    assert en.getoption(proj_new, en.UNBALANCED) == en.getoption(
        proj_inp, en.UNBALANCED)
    assert en.getoption(proj_new, en.CHECKFREQ) == en.getoption(
        proj_inp, en.CHECKFREQ)
    assert en.getoption(proj_new, en.MAXCHECK) == en.getoption(
        proj_inp, en.MAXCHECK)
    assert en.getoption(proj_new, en.DAMPLIMIT) == en.getoption(
        proj_inp, en.DAMPLIMIT)
    assert en.getoption(proj_new, en.SP_DIFFUS) == en.getoption(
        proj_inp, en.SP_DIFFUS)
    assert en.getoption(proj_new, en.BULKORDER) == en.getoption(
        proj_inp, en.BULKORDER)
    assert en.getoption(proj_new, en.WALLORDER) == en.getoption(
        proj_inp, en.WALLORDER)
    assert en.getoption(proj_new, en.TANKORDER) == en.getoption(
        proj_inp, en.TANKORDER)
    assert en.getoption(proj_new, en.CONCENLIMIT) == en.getoption(
        proj_inp, en.CONCENLIMIT)
    assert en.getqualinfo(proj_new) == en.getqualinfo(
        proj_inp)


def test_populate_project_times(
        dict_from_inp_without_gpv, proj_from_inp_without_gpv):
    # If a dict generated from an .inp file without a GPV is supplied,
    # Then when a new project is generated using this dict
    proj_new = epw.populate_project(
        dict_from_inp_without_gpv, rpt_file='outputs/test.rpt')
    # The times of the new project should match those in a project
    # generated directly the .inp file
    proj_inp = proj_from_inp_without_gpv
    assert en.gettimeparam(proj_new, en.DURATION) == en.gettimeparam(
        proj_inp, en.DURATION)
    assert en.gettimeparam(proj_new, en.HYDSTEP) == en.gettimeparam(
        proj_inp, en.HYDSTEP)
    assert en.gettimeparam(proj_new, en.QUALSTEP) == en.gettimeparam(
        proj_inp, en.QUALSTEP)
    assert en.gettimeparam(proj_new, en.PATTERNSTART) == en.gettimeparam(
        proj_inp, en.PATTERNSTART)
    assert en.gettimeparam(proj_new, en.REPORTSTEP) == en.gettimeparam(
        proj_inp, en.REPORTSTEP)
    assert en.gettimeparam(proj_new, en.REPORTSTART) == en.gettimeparam(
        proj_inp, en.REPORTSTART)
    assert en.gettimeparam(proj_new, en.RULESTEP) == en.gettimeparam(
        proj_inp, en.RULESTEP)
    assert en.gettimeparam(proj_new, en.STATISTIC) == en.gettimeparam(
        proj_inp, en.STATISTIC)
    assert en.gettimeparam(proj_new, en.STARTTIME) == en.gettimeparam(
        proj_inp, en.STARTTIME)


def test_populate_project_patterns(
        dict_from_inp_without_gpv, proj_from_inp_without_gpv):
    # If a dict generated from an .inp file without a GPV is supplied,
    # Then when a new project is generated using this dict
    proj_new = epw.populate_project(
        dict_from_inp_without_gpv, rpt_file='outputs/test.rpt')
    # The pattern data of the new project should match that in a
    # project generated directly the .inp file
    proj_inp = proj_from_inp_without_gpv
    num_patterns_new = en.getcount(proj_new, en.PATCOUNT)
    assert num_patterns_new == en.getcount(
        proj_inp, en.PATCOUNT)
    for index in range(1, num_patterns_new+1):
        length_new = en.getpatternlen(proj_new, index)
        length_from_inp = en.getpatternlen(proj_inp, index)
        assert length_new == length_from_inp
        assert en.getpatternid(proj_new, index) == en.getpatternid(
            proj_inp, index)
        values_new = [en.getpatternvalue(proj_new, index, step)
                      for step in range(1, length_new + 1)]
        values_from_inp = [en.getpatternvalue(
            proj_inp, index, step)
                           for step in range(1, length_from_inp + 1)]
        assert values_new == values_from_inp


def test_populate_project_curves(
        dict_from_inp_without_gpv, proj_from_inp_without_gpv):
    # If a dict generated from an .inp file without a GPV is supplied,
    # Then when a new project is generated using this dict
    proj_new = epw.populate_project(
        dict_from_inp_without_gpv, rpt_file='outputs/test.rpt')
    # The curve data of the new project should match that in a
    # project generated directly the .inp file
    proj_inp = proj_from_inp_without_gpv
    num_curves_new = en.getcount(proj_new, en.CURVECOUNT)
    assert num_curves_new == en.getcount(
        proj_inp, en.CURVECOUNT)
    for index in range(1, num_curves_new+1):
        length_new = en.getcurvelen(proj_new, index)
        length_from_inp = en.getcurvelen(proj_inp, index)
        assert length_new == length_from_inp
        assert en.getcurveid(proj_new, index) == en.getcurveid(
            proj_inp, index)
        values_new = [en.getcurvevalue(proj_new, index, step)
                      for step in range(1, length_new + 1)]
        values_from_inp = [en.getcurvevalue(
            proj_inp, index, step)
                           for step in range(1, length_from_inp + 1)]
        assert values_new == values_from_inp
        assert en.getcurvetype(proj_new, index) == en.getcurvetype(
            proj_inp, index)


def test_populate_project_links(
        dict_from_inp_without_gpv, proj_from_inp_without_gpv):
    # Links and nodes may not be generated in the same order, so hard to
    # compare two projects.
    # Instead, rely on comparison of simulation results.
    assert True


# def test_compare_inp_files(
#         dict_from_inp_without_gpv, proj_from_inp_without_gpv):
#     # To assist with trouble shooting, create .inp files from the two
#     # projects for comparison. Components should match but may be in
#     # different orders.
#     proj_new = epw.populate_project(
#         dict_from_inp_without_gpv, rpt_file='outputs/test.rpt')
#     en.saveinpfile(proj_from_inp_without_gpv, 'outputs/from_proj_inp.inp')
#     en.saveinpfile(proj_new, 'outputs/from_proj_new.inp')


def test_simulation_results_match(
        dict_from_inp_without_gpv, proj_from_inp_without_gpv):
    # If a dict generated from an .inp file is supplied,
    # Then when a new project is generated using this dict
    proj_new = epw.populate_project(
        dict_from_inp_without_gpv, rpt_file='outputs/test.rpt')
    # The results from a simulation using the new project should match those
    # of a project generated directly the .inp file
    # (have to check individual components, as order/indices may differ)
    outputs_new = es.simulate_df(proj_new)
    outputs_inp = es.simulate_df(proj_from_inp_without_gpv)
    # 1. Ranges
    for key in outputs_new.Ranges:
        assert round(outputs_new.Ranges[key]['minval'], 2) == round(
            outputs_inp.Ranges[key]['minval'], 2)
        assert round(outputs_new.Ranges[key]['maxval'], 2) == round(
            outputs_inp.Ranges[key]['maxval'], 2)
    # 2. Results at time 0
    links = [
        'P1', 'P2', 'P3', 'pump1', 'prv', 'psv', 'pbv', 'fcv', 'tcv']
    nodes = ['J0', 'J1', 'J2', 'J3', 'J4', 'J5', 'J7', 'R1', 'T1']
    time = 0
    for link in links:
        for attribute in outputs_new.HydraulicLinks[time][link]:
            assert round(
                outputs_new.HydraulicLinks[time][link][attribute], 2) == round(
                    outputs_inp.HydraulicLinks[time][link][attribute], 2)
        for attribute in outputs_new.QualityLinks[time][link]:
            assert round(
                outputs_new.QualityLinks[time][link][attribute], 2) == round(
                    outputs_inp.QualityLinks[time][link][attribute], 2)
    for node in nodes:
        for attribute in outputs_new.HydraulicNodes[time][node]:
            assert round(
                outputs_new.HydraulicNodes[time][node][attribute], 2) == round(
                outputs_inp.HydraulicNodes[time][node][attribute], 2)
        for attribute in outputs_new.QualityNodes[time][node]:
            assert round(
                outputs_new.QualityNodes[time][node][attribute], 2) == round(
                outputs_inp.QualityNodes[time][node][attribute], 2)
    # 3. Results at time 86400
    time = 43200
    for link in links:
        for attribute in outputs_new.HydraulicLinks[time][link]:
            print('\noutputs_new.HydraulicLinks[{}][{}][{}] = {}'.format(
                time, link, attribute, outputs_new.HydraulicLinks[
                    time][link][attribute]
            ))
            print('outputs_inp.HydraulicLinks[{}][{}][{}] = {}\n'.format(
                time, link, attribute, outputs_inp.HydraulicLinks[
                    time][link][attribute]
            ))
            assert round(
                outputs_new.HydraulicLinks[time][link][attribute], 2) == round(
                    outputs_inp.HydraulicLinks[time][link][attribute], 2)
        for attribute in outputs_new.QualityLinks[time][link]:
            print('\noutputs_new.QualityLinks[{}][{}][{}] = {}'.format(
                time, link, attribute, outputs_new.QualityLinks[
                    time][link][attribute]
            ))
            print('outputs_inp.QualityLinks[{}][{}][{}] = {}\n'.format(
                time, link, attribute, outputs_inp.QualityLinks[
                    time][link][attribute]
            ))
            assert round(
                outputs_new.QualityLinks[time][link][attribute], 2) == round(
                    outputs_inp.QualityLinks[time][link][attribute], 2)
    for node in nodes:
        for attribute in outputs_new.HydraulicNodes[time][node]:
            print('\noutputs_new.HydraulicNodes[{}][{}][{}] = {}'.format(
                time, node, attribute, outputs_new.HydraulicNodes[
                    time][node][attribute]
            ))
            print('outputs_inp.HydraulicNodes[{}][{}][{}] = {}\n'.format(
                time, node, attribute, outputs_inp.HydraulicNodes[
                    time][node][attribute]
            ))
            assert round(
                outputs_new.HydraulicNodes[time][node][attribute], 2) == round(
                outputs_inp.HydraulicNodes[time][node][attribute], 2)
        for attribute in outputs_new.QualityNodes[time][node]:
            print('\noutputs_new.QualityNodes[{}][{}][{}] = {}'.format(
                time, node, attribute, outputs_new.QualityNodes[
                    time][node][attribute]
            ))
            print('outputs_inp.QualityNodes[{}][{}][{}] = {}\n'.format(
                time, node, attribute, outputs_inp.QualityNodes[
                    time][node][attribute]
            ))
            assert round(
                outputs_new.QualityNodes[time][node][attribute], 2) == round(
                outputs_inp.QualityNodes[time][node][attribute], 2)
