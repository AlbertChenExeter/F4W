import pytest
from epanetmodel import EPAnetModel
from enumerations import ModelSources, NodeTypes, LinkTypes


def test_init_without_inp():
    # If only the model name is specified
    network_name = 'name'
    # Then when a model is generated, an exception should be raised
    with pytest.raises(Exception) as e:
        assert EPAnetModel(network_name=network_name)
        assert 'RROR: No model available to load' in str(e.value)


def test_init_with_invalid_inp():
    # If an invalid .inp file name is specified
    network_name = 'name'
    filename = 'invalid'
    # Then when a model is generated an exception should be raised
    with pytest.raises(Exception) as e:
        assert EPAnetModel(
            network_name=network_name, filename=filename)
    assert str(e.value) == "Error 302: cannot open input file"


def test_init_with_inp_with_non_zero_pattern_start():
    # If a valid .inp file is provided
    network_name = 'name'
    filename = './test_inputs/test_zero_pattern_start.inp'
    # Then after a model has been generated
    model = EPAnetModel(network_name=network_name, filename=filename)
    # An EPANET project should have been created from the inp_model (for
    # testing purposes only)
    assert model.proj_from_inp_model
    # And an EPANET project should have been generated for use in simulations
    assert model.proj_for_simulation
    # And the model source should have been set to 'Inp'
    assert model.model_source == ModelSources.Inp
    # And it should be possible to run a simulation from proj_from_inp_model
    # with no error
    model.simulate_full_from_inp_model()
    # And it should be possible to run a simulation from proj_for_simulation
    # with no error
    model.simulate_full()
    # # And the length and content of the dictionaries created should match the
    # # components in the .inp file


def test_get_node_ids_junctions():
    # If an .inp file with junctions ['J0', 'J1', 'J2', 'J3', 'J4', 'J5', 'J7']
    # is provided
    network_name = 'name'
    filename = './test_inputs/test_zero_pattern_start.inp'
    # Then after a model has been generated
    model = EPAnetModel(network_name=network_name, filename=filename)
    # The jucnction ids can be retrieved
    junction_ids = model.get_node_ids(NodeTypes.Junction)
    assert junction_ids == ['J0', 'J1', 'J2', 'J3', 'J4', 'J5', 'J7']
