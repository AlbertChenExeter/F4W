# Description of EPANET input files

## d-town.inp
* Demo network

## EXNET.inp
* Demo network

## net1.inp
* Demo network

## WIS309.inp
* Model provided by SWW, covering the Great Torrington DMA and wider area (extending from Okehampton in the south to Great Torrington in the north).
* Nodes within Great Torrington DMA can be identified by their demand pattern (‘309D07Dom’ or ‘309D07UFW’) if they have demand.
* Coordinate referencing system used is OSGB 1936 / British National Grid.
* This is not compatible with EPANET2.2, as this version of EPANET has a reduced character limit for IDs.

## WIS309_names_shortened.inp
* Copy of WIS309.inp with the longest IDs shortened to provide compatibility with EPANET2.2.

## 309D07_DMA.inp
* Reduced version of WIS309_names_shortened.inp, containing just the 309D07 (Great Torrington) DMA.
* Import meter for the DMA is located at the outlet of the Moortown service reservoir, so components upstream of this reservoir are removed.
* Modelling of Moortown service reservoir (`Moortown_SR`) changed from an EPANET `Tank` to a `Reservoir` (since the supply to this reservoir is not included in the DMA model). This matches how Prewley and Northcombe service reservoirs are modelled in the original (full) EPANET model.
* The `Head` of the new reservoir is set to the sum of the `Elevation` and `InitLevel` of the previous tank. 