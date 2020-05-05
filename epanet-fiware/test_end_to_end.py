# import pytest

# from epanetmodel import EPAnetModel
# from ngsi_ld_writer import CoordinateSystem


# @pytest.fixture
# def model_posted():
#     network_name = 'name'
#     filename = './test_inputs/test_without_gpv.inp'
#     inp_coordinate_system = CoordinateSystem.osgb
#     model_posted = EPAnetModel(
#         network_name=network_name, filename=filename,
#         inp_coordinate_system=inp_coordinate_system)
#     gateway_server = 'http://52.209.14.104:1026'
#     model_posted.post_network_model(gateway_server)
#     return model_posted


# @pytest.fixture
# def model_retrieved():
#     network_name = 'name'
#     gateway_server = 'http://52.209.14.104:1026'
#     model_retrieved = EPAnetModel(network_name=network_name)
#     model_retrieved.populate_project_from_fiware(gateway_server)
#     return model_retrieved


# # If a network is stored in a database, using the WaterNetworkManagement
# # datamodel (`model_posted`)
# # And this network is retrieved and used to generate a model dictionary
# # (`model_retrieved`)
# # Then the dictionary components used in
# # epanet_project_writer.py should match the components of a dictionary

# # def test_patterns_with_fiware(model_posted, model_retrieved):
# #     # 1. There should be the correct number of patterns
# #     assert len(model_posted.epanet_model['Pattern']) == len(
# #         model_retrieved.fiware_model['Pattern'])


# # def test_curves_with_fiware(model_posted, model_retrieved):
# #     # 1. There should be the correct number of curves
# #     assert len(model_posted.epanet_model['Curve']) == len(
# #         model_retrieved.fiware_model['Curve'])


# # def test_cv_pipes_with_fiware(model_posted, model_retrieved):
# #     # 1. There should be the correct number of check valve pipes
# #     assert len(model_posted.epanet_model['CheckValvePipe']) == len(
# #         model_retrieved.fiware_model['CheckValvePipe'])


# # def test_pipes_with_fiware(model_posted, model_retrieved):
# #     # 1. There should be the correct number of pipes
# #     assert len(model_posted.epanet_model['Pipe']) == len(
# #         model_retrieved.fiware_model['Pipe'])


# # def test_pumps_with_fiware(model_posted, model_retrieved):
# #     # 1. There should be the correct number of pumps
# #     assert len(model_posted.epanet_model['Pump']) == len(
# #         model_retrieved.fiware_model['Pump'])


# # def test_prvs_with_fiware(model_posted, model_retrieved):
# #     # 1. There should be the correct number of prvs
# #     assert len(model_posted.epanet_model['PRValve']) == len(
# #         model_retrieved.fiware_model['PRValve'])


# # def test_psvs_with_fiware(model_posted, model_retrieved):
# #     # 1. There should be the correct number of psvs
# #     assert len(model_posted.epanet_model['PSValve']) == len(
# #         model_retrieved.fiware_model['PSValve'])


# # def test_pbvs_with_fiware(model_posted, model_retrieved):
# #     # 1. There should be the correct number of pbvs
# #     assert len(model_posted.epanet_model['PBValve']) == len(
# #         model_retrieved.fiware_model['PBValve'])


# # def test_fcvs_with_fiware(model_posted, model_retrieved):
# #     # 1. There should be the correct number of fcvs
# #     assert len(model_posted.epanet_model['FCValve']) == len(
# #         model_retrieved.fiware_model['FCValve'])


# # def test_tcvs_with_fiware(model_posted, model_retrieved):
# #     # 1. There should be the correct number of tcvs
# #     assert len(model_posted.epanet_model['TCValve']) == len(
# #         model_retrieved.fiware_model['TCValve'])


# # def test_gpvs_with_fiware(model_posted, model_retrieved):
# #     # 1. There should be the correct number of gpvs
# #     assert len(model_posted.epanet_model['GPValve']) == len(
# #         model_retrieved.fiware_model['GPValve'])


# def test_reservoirs_with_fiware(model_posted, model_retrieved):
#     # 1. There should be the correct number of reservoirs
#     assert len(model_posted.epanet_model['Reservoir']) == len(
#         model_retrieved.fiware_model['Reservoir'])


# def test_tanks_with_fiware(model_posted, model_retrieved):
#     # 1. There should be the correct number of tanks
#     assert len(model_posted.epanet_model['Tank']) == len(
#         model_retrieved.fiware_model['Tank'])


# def test_junctions_with_fiware(model_posted, model_retrieved):
#     # 1. There should be the correct number of junctions
#     assert len(model_posted.epanet_model['Junction']) == len(
#         model_retrieved.fiware_model['Junction'])


# # def test_options_with_fiware(model_posted, model_retrieved):
# #     # 1. There should be the correct number of options
# #     assert len(model_posted.epanet_model['Options']) == len(
# #         model_retrieved.fiware_model['Options'])


# # # def test_simulation_with_fiware():
# # #     # If a network is stored in a database, using the
# # #     # WaterNetworkManagement datamodel
# # #     network_name = 'name'
# # #     filename = './test_inputs/test_without_gpv.inp'
# # #     model_posted = EPAnetModel(
# # #         network_name=network_name, filename=filename)
# # #     gateway_server = 'http://52.209.14.104:1026'
# # #     model_posted.post_network_model(gateway_server)

# # #     # And this network is retrieved and used to run a simulation with
# # #     #  the same time parameters and options as in the original .inp file
# # #     model_retrieved = EPAnetModel(network_name=network_name)
# # #     model_retrieved.populate_project_from_fiware(gateway_server)
# # #     model_retrieved.simulate_from_generated_model_from_fiware()

# # #     # Then the results should match those of a simulation run directly
# # #     # from the .inp file
