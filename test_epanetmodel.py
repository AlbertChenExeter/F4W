import pytest
from epanetmodel import EPAnetModel


def test_init_without_inp():
    # If only the model name is specified
    network_name = 'name'
    # Then when a model is generated
    model = EPAnetModel(network_name=network_name)
    # The name should match that supplied
    assert model.name == 'name'
    # And it should have no associated .inp file
    assert model.inp_file is None


def test_init_with_invalid_inp():
    # If an invalid .inp file name is specified
    network_name = 'name'
    filename = 'invalid'
    # Then when a model is generated an exception should be raised
    with pytest.raises(Exception) as e:
        assert EPAnetModel(
            network_name=network_name, filename=filename)
    assert str(e.value) == "Error 302: cannot open input file"


def test_init_with_inp_with_non_zero_pattern_start(capsys):
    # If an .inp file is provided
    network_name = 'name'
    filename = './test_inputs/test_zero_pattern_start.inp'
    # Then after a model has been generated
    model = EPAnetModel(network_name=network_name, filename=filename)
    # An epanet project should have been created
    assert model.inp_proj
    # And it should be possible to run a simulation from the .inp file with no
    # error
    model.simulate_from_inp()
    # # And the length and content of the dictionaries created should match the
    # # components in the .inp file
