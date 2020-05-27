import epanet.toolkit as en
from enumerations import LinkTypes, NodeTypes, QualityInfo


def set_qual_info(
        proj, info: QualityInfo):
    en.setqualtype(
        ph=proj,
        qualType=info.QualType,
        chemName=info.ChemName,
        chemUnits=info.ChemUnits,
        traceNode=info.TraceNode)
    return proj


def set_link_value(
        proj, link_id: int, prop: int, value: float):
    link_index = en.getlinkindex(ph=proj, id=link_id)
    en.setlinkvalue(ph=proj, index=link_index, property=prop, value=value)
    return proj


def set_node_value(
        proj, node_id: int, prop: int, value: float):
    node_index = en.getnodeindex(ph=proj, id=node_id)
    en.setnodevalue(ph=proj, index=node_index, property=prop, value=value)
    return proj


def populate_project(model_dict: dict, rpt_file: str):
    print('Populating EPANET project from Python dictionary')
    units_type = int(model_dict['Options']['FlowUnits'])
    head_loss_type = int(model_dict['Options']['HeadLossFormula'])
    proj = en.createproject()
    en.init(ph=proj,
            rptFile=rpt_file, outFile='',
            unitsType=units_type, headLossType=head_loss_type)
    # Default to a 'chemical' quality analysis
    en.setqualtype(ph=proj,
                   qualType=en.CHEM,
                   chemName='chemical',
                   chemUnits='chemical units',
                   traceNode='')
    for component in model_dict:
        proj, model_dict = _generate_components(proj, component, model_dict)
    return proj


def _generate_components(proj, component_type: str, model_dict: dict):
    method_names = {
        'Times': '_set_times',
        'Options': '_set_options',
        'Junction': '_generate_junctions',
        'Reservoir': '_generate_reservoirs',
        'Tank': '_generate_tanks',
        'CheckValvePipe': '_generate_pipes',
        'Pipe': '_generate_pipes',
        'Pump': '_generate_pumps',
        'PRValve': '_generate_valves',
        'PSValve': '_generate_valves',
        'PBValve': '_generate_valves',
        'FCValve': '_generate_valves',
        'TCValve': '_generate_valves',
        'GPValve': '_generate_valves',
        'Pattern': '_generate_patterns',
        'Curve': '_generate_curves'
    }
    method_name = method_names.get(component_type)
    if method_name:
        method = globals()[method_name]
        proj, model_dict = method(proj, component_type, model_dict)
    return proj, model_dict


def _set_times(proj, component_type: str, model_dict: dict):
    time_data = model_dict[component_type]
    en.settimeparam(proj, en.DURATION, time_data['Duration'])
    en.settimeparam(proj, en.HYDSTEP, time_data['HydraulicStep'])
    en.settimeparam(proj, en.QUALSTEP, time_data['QualityStep'])
    en.settimeparam(proj, en.PATTERNSTART, time_data['PatternStart'])
    en.settimeparam(proj, en.REPORTSTEP, time_data['ReportStep'])
    en.settimeparam(proj, en.REPORTSTART, time_data['ReportStart'])
    en.settimeparam(proj, en.RULESTEP, time_data['RuleStep'])
    en.settimeparam(proj, en.STATISTIC, time_data['Statistic'])
    en.settimeparam(proj, en.STARTTIME, time_data['StartTime'])
    return proj, model_dict


def _set_options(proj, component_type: str, model_dict: dict):
    options_data = model_dict[component_type]
    if options_data['Trials']:
        en.setoption(proj, en.TRIALS, options_data['Trials'])
    if options_data['Accuracy']:
        en.setoption(proj, en.ACCURACY, options_data['Accuracy'])
    if options_data['Tolerance']:
        en.setoption(proj, en.TOLERANCE, options_data['Tolerance'])
    if options_data['EmitterExponent']:
        en.setoption(proj, en.EMITEXPON, options_data['EmitterExponent'])
    if options_data['GlobalDemandMultiplier']:
        en.setoption(
            proj, en.DEMANDMULT, options_data['GlobalDemandMultiplier'])
    if options_data['HeadError']:
        en.setoption(proj, en.HEADERROR, options_data['HeadError'])
    if options_data['FlowChange']:
        en.setoption(proj, en.FLOWCHANGE, options_data['FlowChange'])
    if options_data['HeadLossFormula']:
        en.setoption(proj, en.HEADLOSSFORM, options_data['HeadLossFormula'])
    if options_data['GlobalEfficiency']:
        en.setoption(proj, en.GLOBALEFFIC, options_data['GlobalEfficiency'])
    if options_data['GlobalEnergyPrice']:
        en.setoption(proj, en.GLOBALPRICE, options_data['GlobalEnergyPrice'])
    if options_data['GlobalEnergyPatternIndex']:
        en.setoption(
            proj, en.GLOBALPATTERN, options_data['GlobalEnergyPatternIndex'])
    if options_data['DemandCharge']:
        en.setoption(proj, en.DEMANDCHARGE, options_data['DemandCharge'])
    if options_data['SpecificGravity']:
        en.setoption(proj, en.SP_GRAVITY, options_data['SpecificGravity'])
    if options_data['SpecificViscosity']:
        en.setoption(proj, en.SP_VISCOS, options_data['SpecificViscosity'])
    if options_data['Unbalanced']:
        en.setoption(proj, en.UNBALANCED, options_data['Unbalanced'])
    if options_data['CheckFreq']:
        en.setoption(proj, en.CHECKFREQ, options_data['CheckFreq'])
    if options_data['MaxCheck']:
        en.setoption(proj, en.MAXCHECK, options_data['MaxCheck'])
    if options_data['DampLimit']:
        en.setoption(proj, en.DAMPLIMIT, options_data['DampLimit'])
    if options_data['SpecificDiffusivity']:
        en.setoption(proj, en.SP_DIFFUS, options_data['SpecificDiffusivity'])
    if options_data['BulkOrder']:
        en.setoption(proj, en.BULKORDER, options_data['BulkOrder'])
    if options_data['WallOrder']:
        en.setoption(proj, en.WALLORDER, options_data['WallOrder'])
    if options_data['TankOrder']:
        en.setoption(proj, en.TANKORDER, options_data['TankOrder'])
    if options_data['ConcenLimit']:
        en.setoption(proj, en.CONCENLIMIT, options_data['ConcenLimit'])
    if all((key in options_data) for key in [
            'QualityType', 'TraceNodeID', 'ChemName', 'ChemUnits']):
        en.setqualtype(
            proj, options_data['QualityType'], options_data['ChemName'],
            options_data['ChemUnits'], options_data['TraceNodeID']
        )
    return proj, model_dict


def _empty_str_if_not_in_dict(key: str, dict: dict) -> str:
    if key in dict:
        return dict[key]
    return ''


def _generate_curves(proj, component_type: str, model_dict: dict):
    for index in model_dict[component_type]:
        curve_data = model_dict[component_type][index]
        en.addcurve(ph=proj, id=curve_data['Name'])
        index_new = en.getcurveindex(ph=proj, id=curve_data['Name'])
        model_dict[component_type][index]['IndexNew'] = index_new
        en.setcurve(
            ph=proj,
            index=index_new,
            xValues=make_array(curve_data['XValues']),
            yValues=make_array(curve_data['YValues']),
            nPoints=curve_data['Length']
        )
    return proj, model_dict


def _generate_patterns(proj, component_type: str, model_dict: dict):
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        en.addpattern(ph=proj, id=data['Name'])
        index_new = en.getpatternindex(ph=proj, id=data['Name'])
        model_dict[component_type][index]['IndexNew'] = index_new
        en.setpattern(
            ph=proj,
            index=index_new,
            values=make_array(data['Values']),
            len=data['Length']
        )
        en.settimeparam(proj, en.PATTERNSTEP, data['PatternStep'])
    return proj, model_dict


def _create_links(proj, component_type: str, model_dict: dict):
    type_index = LinkTypes[component_type].value
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        en.addlink(
            ph=proj,
            id=data['Name'],
            linkType=type_index,
            fromNode=data['StartNodeID'],
            toNode=data['EndNodeID']
        )
        index_new = en.getlinkindex(proj, data['Name'])
        model_dict[component_type][index]['IndexNew'] = index_new
    return proj, model_dict


def _generate_pipes(proj, component_type: str, model_dict: dict):
    proj, model_dict = _create_links(proj, component_type, model_dict)
    for index in model_dict[component_type]:
        pipe_data = model_dict[component_type][index]
        proj = add_pipe_data(proj, pipe_data)
    return proj, model_dict


def _generate_valves(proj, component_type: str, model_dict: dict):
    proj, model_dict = _create_links(proj, component_type, model_dict)
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        proj = add_valve_data(proj, data)
    return proj, model_dict


def _generate_pumps(proj, component_type: str, model_dict: dict):
    proj, model_dict = _create_links(proj, component_type, model_dict)
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        curves = model_dict['Curve']
        proj = add_pump_data(proj, data, curves)
    return proj, model_dict


def _create_nodes(proj, component_type: str, model_dict: dict):
    type_index = NodeTypes[component_type].value
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        en.addnode(ph=proj, id=data['Name'], nodeType=type_index)
        index_new = en.getnodeindex(ph=proj, id=data['Name'])
        model_dict[component_type][index]['IndexNew'] = index_new
        en.setnodevalue(
            ph=proj,
            index=index_new,
            property=en.INITQUAL,
            value=data['InitQuality']
        )
    return proj, model_dict


def _generate_junctions(proj, component_type: str, model_dict: dict):
    proj, model_dict = _create_nodes(proj, component_type, model_dict)
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        patterns = model_dict['Pattern']
        proj = add_junction_data(
            proj, data, patterns
        )
    return proj, model_dict


def _generate_reservoirs(proj, component_type: str, model_dict: dict):
    proj, model_dict = _create_nodes(proj, component_type, model_dict)
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        patterns = model_dict['Pattern']
        proj = add_reservoir_data(
            proj, data, patterns
        )
    return proj, model_dict


def _generate_tanks(proj, component_type: str, model_dict: dict):
    proj, model_dict = _create_nodes(proj, component_type, model_dict)
    for index in model_dict[component_type]:
        data = model_dict[component_type][index]
        curves = model_dict['Curve']
        proj = add_tank_data(
            proj, data, curves
        )
    return proj, model_dict


def make_array(values):
    dbl_arr = en.doubleArray(len(values))
    for i in range(len(values)):
        dbl_arr[i] = values[i]
    return dbl_arr


def add_pipe_data(generated_proj, pipe_data: dict):
    en.setlinkvalue(
        ph=generated_proj,
        index=pipe_data['IndexNew'],
        property=en.KBULK,
        value=pipe_data['KBulk']
    )
    en.setlinkvalue(
        ph=generated_proj,
        index=pipe_data['IndexNew'],
        property=en.KWALL,
        value=pipe_data['KWall']
    )
    en.setpipedata(
        ph=generated_proj,
        index=pipe_data['IndexNew'],
        length=pipe_data['Length'],
        diam=pipe_data['Diameter'],
        rough=pipe_data['Roughness'],
        mloss=pipe_data['MinorLossCoeff']
    )
    # Set initial status if not a check valve pipe
    if pipe_data['LinkType'] == 1:
        en.setlinkvalue(
            ph=generated_proj,
            index=pipe_data['IndexNew'],
            property=en.INITSTATUS,
            value=pipe_data['InitStatus']
        )
    return generated_proj


def add_valve_data(generated_proj, valve_data: dict):
    en.setlinkvalue(
        ph=generated_proj,
        index=valve_data['IndexNew'],
        property=en.DIAMETER,
        value=valve_data['Diameter']
    )
    if valve_data['MinorLossCoeff'] != 0:
        en.setlinkvalue(
            ph=generated_proj,
            index=valve_data['IndexNew'],
            property=en.MINORLOSS,
            value=valve_data['MinorLossCoeff']
        )
    if valve_data['LinkType'] == 8:
        # InitSetting cannot be set for GPVs (link type 8). Instead, a head
        # loss curve ID needs to be set, but there is no toolkit function for
        # this at present.
        raise RuntimeError(
            """ERROR: Model contains a general purpose valve, but the """
            """EPANET toolkit has no functionality at present to set """
            """the head curve for these""")
    else:
        en.setlinkvalue(
            ph=generated_proj,
            index=valve_data['IndexNew'],
            property=en.INITSETTING,
            value=valve_data['InitSetting']
        )
    return generated_proj


def add_pump_data(generated_proj, pump_data: dict,
                  curves: dict):
    en.setlinkvalue(
        ph=generated_proj,
        index=pump_data['IndexNew'],
        property=en.INITSTATUS,
        value=pump_data['InitStatus']
    )
    en.setlinkvalue(
        ph=generated_proj,
        index=pump_data['IndexNew'],
        property=en.INITSETTING,
        value=pump_data['InitSetting']
    )
    if pump_data['HCurveName']:
        index_h_curve_new = en.getcurveindex(
            ph=generated_proj, id=pump_data['HCurveName'])
        en.setheadcurveindex(
            ph=generated_proj,
            linkIndex=pump_data['IndexNew'],
            curveIndex=index_h_curve_new
        )
    else:
        en.setlinkvalue(
            ph=generated_proj,
            index=pump_data['IndexNew'],
            property=en.PUMP_POWER,
            value=pump_data['PowerRating']
        )
    if pump_data['ECurveName']:
        index_e_curve_new = en.getcurveindex(
            ph=generated_proj, id=pump_data['ECurveName'])
        en.setlinkvalue(
            ph=generated_proj,
            index=pump_data['IndexNew'],
            property=en.PUMP_ECURVE,
            value=index_e_curve_new
        )
    if pump_data['ECost']:
        en.setlinkvalue(
            ph=generated_proj,
            index=pump_data['IndexNew'],
            property=en.PUMP_ECOST,
            value=pump_data['ECost']
        )
    if pump_data['EPatternName']:
        index_e_pattern = en.getpatternindex(
            ph=generated_proj, id=pump_data['EPatternName'])
        en.setlinkvalue(
            ph=generated_proj,
            index=pump_data['IndexNew'],
            property=en.PUMP_EPAT,
            value=index_e_pattern
        )
    return generated_proj


def add_junction_data(generated_proj, junction_data: dict,
                      patterns: dict):
    if junction_data['DemandPatternName']:
        pattern_id = junction_data['DemandPatternName']
    else:
        pattern_id = ''
    en.setjuncdata(
        ph=generated_proj,
        index=junction_data['IndexNew'],
        elev=junction_data['Elevation'],
        dmnd=junction_data['BaseDemand'],
        dmndpat=pattern_id
    )
    en.setnodevalue(
        ph=generated_proj,
        index=junction_data['IndexNew'],
        property=en.EMITTER,
        value=junction_data['Emitter']
    )
    generated_proj = _set_source(generated_proj, junction_data, patterns)
    return generated_proj


def add_reservoir_data(generated_proj, reservoir_data: dict,
                       patterns: dict):
    en.setnodevalue(
        ph=generated_proj,
        index=reservoir_data['IndexNew'],
        property=en.ELEVATION,
        value=reservoir_data['Elevation']
    )
    # Need to extract Head pattern from inp file and set
    # (not sure how to extract?)
    generated_proj = _set_source(generated_proj, reservoir_data, patterns)
    return generated_proj


def add_tank_data(generated_proj, tank_data: dict,
                  curves: dict):
    if tank_data['VolumeCurveName']:
        volume_curve_id = tank_data['VolumeCurveName']
    else:
        volume_curve_id = ''
    en.settankdata(
        ph=generated_proj,
        index=tank_data['IndexNew'],
        elev=tank_data['Elevation'],
        initlvl=tank_data['InitLevel'],
        minlvl=tank_data['MinLevel'],
        maxlvl=tank_data['MaxLevel'],
        diam=tank_data['Diameter'],
        minvol=tank_data['MinVolume'],
        volcurve=volume_curve_id
    )
    # EPANET source code does not deal with elevation and levels correctly in
    # settankdata, so set again with setnodevalue.
    en.setnodevalue(
        ph=generated_proj,
        index=tank_data['IndexNew'],
        property=en.ELEVATION,
        value=tank_data['Elevation']
    )
    en.setnodevalue(
        ph=generated_proj,
        index=tank_data['IndexNew'],
        property=en.MINLEVEL,
        value=tank_data['MinLevel']
    )
    en.setnodevalue(
        ph=generated_proj,
        index=tank_data['IndexNew'],
        property=en.MAXLEVEL,
        value=tank_data['MaxLevel']
    )
    if tank_data['MixFraction']:
        en.setnodevalue(
            ph=generated_proj,
            index=tank_data['IndexNew'],
            property=en.MIXFRACTION,
            value=tank_data['MixFraction']
        )
    else:
        en.setnodevalue(
            ph=generated_proj,
            index=tank_data['IndexNew'],
            property=en.MIXFRACTION,
            value=1
        )
    en.setnodevalue(
            ph=generated_proj,
            index=tank_data['IndexNew'],
            property=en.TANK_KBULK,
            value=tank_data['KBulk']
        )
    generated_proj = _set_source(generated_proj, tank_data, curves)
    return generated_proj


def _set_source(generated_proj, node_data: dict,
                patterns: dict):
    if node_data['SourcePatternName']:
        source_pattern_id = node_data['SourcePatternName']
        index_source_pattern_new = en.getpatternindex(
            ph=generated_proj,
            id=source_pattern_id
        )
        en.setnodevalue(
            ph=generated_proj,
            index=node_data['IndexNew'],
            property=en.SOURCEPAT,
            value=index_source_pattern_new
        )
    if node_data['SourceQuality'] is not None:
        en.setnodevalue(
            ph=generated_proj,
            index=node_data['IndexNew'],
            property=en.SOURCEQUAL,
            value=node_data['SourceQuality']
        )
    if node_data['SourceType'] is not None:
        en.setnodevalue(
            ph=generated_proj,
            index=node_data['IndexNew'],
            property=en.SOURCETYPE,
            value=node_data['SourceType']
        )
    return generated_proj
