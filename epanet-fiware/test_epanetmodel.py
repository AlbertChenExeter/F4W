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


def test_init_with_inp_with_non_zero_pattern_start():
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


def test_select_model_no_data():
    # If an empty model is generated
    network_name = 'name'
    model = EPAnetModel(network_name=network_name)
    # Then when selecting a model, an exception with an appropriate message
    # should be raised
    with pytest.raises(Exception) as e:
        assert model._select_model()
        assert 'ERROR: No model loaded' in str(e.value)


def test_select_model_inp_data():
    # If an  model is generated that contains an epanet model
    network_name = 'name'
    epanet_model = 'epanet_model'
    model = EPAnetModel(network_name=network_name)
    model.epanet_model = epanet_model
    # Then when model data is selected
    model_data = model._select_model()
    # The model data returned should match the epanet model
    assert model_data == epanet_model


def test_select_model_fiware_data():
    # If an  model is generated that contains an epanet model and fiware model
    network_name = 'name'
    epanet_model = 'epanet_model'
    fiware_model = 'fiware_model'
    model = EPAnetModel(network_name=network_name)
    model.epanet_model = epanet_model
    model.fiware_model = fiware_model
    # Then when model data is selected
    model_data = model._select_model()
    # The model data returned should match the fiware model
    assert model_data == fiware_model
