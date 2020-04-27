import pytest
from math import pi
import epanet.toolkit as en

import epanet_project_writer as epw
import epanet_project_reader as epr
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
    # If a dict generated from a .inp file containing a GPV is supplied,
    # Then creating a new project is using this dict should result in an error,
    # since the EPANET toolkit is missig a function to set the head curve for
    # a GPV
    with pytest.raises(Exception) as e:
        assert epw.populate_project(
            dict_from_inp_with_gpv, rpt_file='outputs/test.rpt')
        assert 'ERROR: Model contains a general purpose valve' in str(e.value)


def test_populate_project_without_gpv(
        dict_from_inp_without_gpv, proj_from_inp_without_gpv):
    # If a dict generated from a .inp file without a GPV is supplied,
    # Then when a new project is generated using this dict
    proj_new = epw.populate_project(
        dict_from_inp_without_gpv, rpt_file='outputs/test.rpt')
    # The options of the new project should match those in a project
    # generated directly the .inp file
    assert en.getflowunits(proj_new) == en.getflowunits(
        proj_from_inp_without_gpv)
    assert en.getoption(proj_new, en.TRIALS) == en.getoption(
        proj_from_inp_without_gpv, en.TRIALS)
    assert en.getoption(proj_new, en.ACCURACY) == en.getoption(
        proj_from_inp_without_gpv, en.ACCURACY)
    assert en.getoption(proj_new, en.TOLERANCE) == en.getoption(
        proj_from_inp_without_gpv, en.TOLERANCE)
    assert en.getoption(proj_new, en.EMITEXPON) == en.getoption(
        proj_from_inp_without_gpv, en.EMITEXPON)
    assert en.getoption(proj_new, en.DEMANDMULT) == en.getoption(
        proj_from_inp_without_gpv, en.DEMANDMULT)
    assert en.getoption(proj_new, en.HEADERROR) == en.getoption(
        proj_from_inp_without_gpv, en.HEADERROR)
    assert en.getoption(proj_new, en.FLOWCHANGE) == en.getoption(
        proj_from_inp_without_gpv, en.FLOWCHANGE)
    assert en.getoption(proj_new, en.HEADLOSSFORM) == en.getoption(
        proj_from_inp_without_gpv, en.HEADLOSSFORM)
    assert en.getoption(proj_new, en.GLOBALEFFIC) == en.getoption(
        proj_from_inp_without_gpv, en.GLOBALEFFIC)
    assert en.getoption(proj_new, en.GLOBALPRICE) == en.getoption(
        proj_from_inp_without_gpv, en.GLOBALPRICE)
    assert en.getoption(proj_new, en.GLOBALPATTERN) == en.getoption(
        proj_from_inp_without_gpv, en.GLOBALPATTERN)
    assert en.getoption(proj_new, en.DEMANDCHARGE) == en.getoption(
        proj_from_inp_without_gpv, en.DEMANDCHARGE)
    assert en.getoption(proj_new, en.SP_GRAVITY) == en.getoption(
        proj_from_inp_without_gpv, en.SP_GRAVITY)
    assert en.getoption(proj_new, en.SP_VISCOS) == en.getoption(
        proj_from_inp_without_gpv, en.SP_VISCOS)
    assert en.getoption(proj_new, en.UNBALANCED) == en.getoption(
        proj_from_inp_without_gpv, en.UNBALANCED)
    assert en.getoption(proj_new, en.CHECKFREQ) == en.getoption(
        proj_from_inp_without_gpv, en.CHECKFREQ)
    assert en.getoption(proj_new, en.MAXCHECK) == en.getoption(
        proj_from_inp_without_gpv, en.MAXCHECK)
    assert en.getoption(proj_new, en.DAMPLIMIT) == en.getoption(
        proj_from_inp_without_gpv, en.DAMPLIMIT)
    assert en.getoption(proj_new, en.SP_DIFFUS) == en.getoption(
        proj_from_inp_without_gpv, en.SP_DIFFUS)
    assert en.getoption(proj_new, en.BULKORDER) == en.getoption(
        proj_from_inp_without_gpv, en.BULKORDER)
    assert en.getoption(proj_new, en.WALLORDER) == en.getoption(
        proj_from_inp_without_gpv, en.WALLORDER)
    assert en.getoption(proj_new, en.TANKORDER) == en.getoption(
        proj_from_inp_without_gpv, en.TANKORDER)
    assert en.getoption(proj_new, en.CONCENLIMIT) == en.getoption(
        proj_from_inp_without_gpv, en.CONCENLIMIT)
    assert en.getqualinfo(proj_new) == en.getqualinfo(
        proj_from_inp_without_gpv)




