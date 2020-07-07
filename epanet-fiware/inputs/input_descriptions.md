# Description of EPANET input files

## d-town.inp

## EXNET.inp

## net1.inp

## WIS309.inp
* Model provided by SWW, covering the Great Torrington DMA and wider area (extending from Okehampton in the south to Great Torrington in the north).
* Nodes within Great Torrington DMA can be identified by their demand pattern (‘309D07Dom’ or ‘309D07UFW’) if they have demand.
* Coordinate referencing system used is OSGB 1936 / British National Grid.
* This is not compatible with EPANET2.2, as this version of EPANET has a reduced character limit for IDs.

## WIS309_names_shortened.inp
* Copy of WIS309.inp with the longest IDs shortened to provide compatibility with EPANET2.2.
