# Notes on usage of `EPAnetModel`

## Arguments

* `network_name` (required): Name for the network being loaded (if retrieving a network using FIWARE, this must match the name used when the network was stored)
* `filename` (optional): EPANET .inp file. If this is provided, then this will be used for any network analysis and simulations instead of FIWARE.
* `output_path` (optional): Location for any EPANET output files to be saved. Default `'.'`.
* `inp_coordinate_system` (optional): Coordinate system used for node coordinates and vertices in the .inp file, of type `ngsi_ld_writer.CoordinateSystem`. Used to convert coordinates to WGS84 when storing network using FIWARE (other coordinate referencing systems will cause an error). WGS84 system is assumed if none specified.
* `gateway_server` (optional): Used to retrieve network using FIWARE if no .inp file is provided.
* `client_id`, `client_secret` and `auth_url` (optional): Provide if required for authentication when posting/retrieving the network model.

## Running a simulation

A full simulation (all time steps at once) is run with:
```
model = EPAnetModel(...)
model_inp.simulate_full()
```

A step-by-step simulation is run with:
```
model = EPAnetModel(...)
model.simulate_init()
while model.simulation_status in [
        SimStatus.initialised, SimStatus.started]:
    model.simulate_step()
```

This automatically closes/ends the hydraulic and quality simultaion when the last time step is reached. To reset the simulation and start again from time zero before reaching the end, do:
```
model.simulate_close()
model.simulate_init()
```



Hydraulic and quality simulation results for links and nodes are stored in `model.results`.

## Retrieving network properties

`get_*` functions are available to retrieve network properties. These can be used to retrieve both static properties (as given in an .inp file) and dynamic data for links and nodes (simulation outputs).

* `get_node_ids(self, node_type: enu.NodeTypes)`: Returns a list of the IDs of all nodes of a specified type.
* `get_link_ids(self, link_type: enu.LinkTypes)`: Returns a list of the IDs of all links of a specified type.
* `get_link_property(self, link_id: str, prop: Union[enu.PipeProperties, enu.PumpProperties, enu.ValveProperties])`: Returns the value of a specified property of a specified link.
* `get_node_property(self, node_id: str, prop: Union[enu.JunctionProperties, enu.ReservoirProperties, enu.TankProperties])`: Returns the value of a specified property of a specified link.

Time parameters used in the simulation can also be retrieved:

* `get_time_param(self, prop: enu.TimeParams)`: Returns the value of a specified time parameter


## Setting network properties

`set_*` functions that can be used to manipulate node and link properties are to be added. Time parameters for the simulation can also be set using `set_time_param(...)`

## Example usage

Example usage is given in `run_analysis.py`. To run a simulation using net1.inp and extract some model properties, for example, do: `python .\run_analysis.py .\inputs\net1.inp outputs`. To store the model using FIWARE, and retrieve in a separate instance, add a `--fiware` flag.
