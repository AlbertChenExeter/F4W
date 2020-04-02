from typing import Optional
import epanet.toolkit as en
import numpy as np
import math
import epanet_project_reader as epr


def make_array(values):
    dbl_arr = en.doubleArray(len(values))
    for i in range(len(values)):
        dbl_arr[i] = values[i]
    return dbl_arr


def level(diameter: float, volume: float,
           volume_curve: Optional[np.array]):
    # Need to update to use volume curve if provided
    radius = diameter / 2
    area = math.pi * radius**2
    return volume / area


def set_times(generated_proj, time_data: dict):
    en.settimeparam(generated_proj, en.DURATION, time_data.Duration)
    en.settimeparam(generated_proj, en.HYDSTEP, time_data.HydraulicStep)
    en.settimeparam(generated_proj, en.QUALSTEP, time_data.QualityStep)
    en.settimeparam(generated_proj, en.PATTERNSTEP, time_data.PatternStep)
    en.settimeparam(generated_proj, en.PATTERNSTART, time_data.PatternStep)
    en.settimeparam(generated_proj, en.REPORTSTEP, time_data.ReportStep)
    en.settimeparam(generated_proj, en.REPORTSTART, time_data.ReportStart)
    en.settimeparam(generated_proj, en.RULESTEP, time_data.RuleStep)
    en.settimeparam(generated_proj, en.STATISTIC, time_data.Statistic)
    en.settimeparam(generated_proj, en.STARTTIME, time_data.StartTime)
    return generated_proj


def set_options(generated_proj, options_data: epr.Options,
                junctions: dict, tanks: dict, reservoirs: dict):
    en.setoption(generated_proj, en.TRIALS, options_data.Trials)
    en.setoption(generated_proj, en.ACCURACY, options_data.Accuracy)
    en.setoption(generated_proj, en.TOLERANCE, options_data.Tolerance)
    en.setoption(generated_proj, en.EMITEXPON, options_data.EmitterExponent)
    en.setoption(generated_proj, en.DEMANDMULT,
                 options_data.GlobalDemandMultiplier)
    en.setoption(generated_proj, en.HEADERROR, options_data.HeadError)
    en.setoption(generated_proj, en.FLOWCHANGE, options_data.FlowChange)
    en.setoption(generated_proj, en.HEADLOSSFORM, options_data.HeadLossFormula)
    en.setoption(generated_proj, en.GLOBALEFFIC, options_data.GlobalEfficiency)
    en.setoption(generated_proj, en.GLOBALPRICE,
                 options_data.GlobalEnergyPrice)
    en.setoption(generated_proj, en.GLOBALPATTERN,
                 options_data.GlobalEnergyPatternIndex)
    en.setoption(generated_proj, en.DEMANDCHARGE, options_data.DemandCharge)
    en.setoption(generated_proj, en.SP_GRAVITY, options_data.SpecificGravity)
    en.setoption(generated_proj, en.SP_VISCOS, options_data.SpecificViscosity)
    en.setoption(generated_proj, en.UNBALANCED, options_data.Unbalanced)
    en.setoption(generated_proj, en.CHECKFREQ, options_data.CheckFreq)
    en.setoption(generated_proj, en.MAXCHECK, options_data.MaxCheck)
    en.setoption(generated_proj, en.DAMPLIMIT, options_data.DampLimit)
    en.setoption(generated_proj, en.SP_DIFFUS,
                 options_data.SpecificDiffusivity)
    en.setoption(generated_proj, en.BULKORDER, options_data.BulkOrder)
    en.setoption(generated_proj, en.WALLORDER, options_data.WallOrder)
    en.setoption(generated_proj, en.TANKORDER, options_data.TankOrder)
    en.setoption(generated_proj, en.CONCENLIMIT, options_data.ConcenLimit)
    index_trace_node_old = options_data.TraceNodeIndex
    if index_trace_node_old != 0:
        nodes = {**junctions, **tanks, **reservoirs}
        index_trace_node_new = nodes[
                index_trace_node_old]['IndexNew']
    else:
        index_trace_node_new = ''
    en.setqualtype(
        generated_proj, options_data.QualityType, options_data.ChemName,
        options_data.ChemUnits, index_trace_node_new
    )
    return generated_proj


def add_link_data(generated_proj, link_data: dict):
    en.setlinkvalue(
        ph=generated_proj,
        index=link_data['IndexNew'],
        property=en.KBULK,
        value=link_data['KBulk']
    )
    en.setlinkvalue(
        ph=generated_proj,
        index=link_data['IndexNew'],
        property=en.KWALL,
        value=link_data['KWall']
    )
    return generated_proj


def add_pipe_data(generated_proj, pipe_data: dict):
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
        property=en.LENGTH,
        value=valve_data['Length']
    )
    en.setlinkvalue(
        ph=generated_proj,
        index=valve_data['IndexNew'],
        property=en.DIAMETER,
        value=valve_data['Diameter']
    )
    en.setlinkvalue(
        ph=generated_proj,
        index=valve_data['IndexNew'],
        property=en.ROUGHNESS,
        value=valve_data['Roughness']
    )
    if valve_data['MinorLossCoeff'] != 0:
        en.setlinkvalue(
            ph=generated_proj,
            index=valve_data['IndexNew'],
            property=en.MINORLOSS,
            value=valve_data['MinorLossCoeff']
        )
    if valve_data['InitSetting'] >= 0:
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
    index_h_curve_old = pump_data['HCurveIndex']
    if index_h_curve_old != 0:
        index_h_curve_new = curves[
            index_h_curve_old]['IndexNew']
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
    if index_h_curve_old != pump_data['ECurveIndex']:
        en.setlinkvalue(
            ph=generated_proj,
            index=pump_data['IndexNew'],
            property=en.PUMP_ECURVE,
            value=pump_data['ECurveIndex']
        )
    if index_h_curve_old != pump_data['ECost']:
        en.setlinkvalue(
            ph=generated_proj,
            index=pump_data['IndexNew'],
            property=en.PUMP_ECOST,
            value=pump_data['ECost']
        )
    if index_h_curve_old != pump_data['EPattern']:
        en.setlinkvalue(
            ph=generated_proj,
            index=pump_data['IndexNew'],
            property=en.PUMP_EPAT,
            value=pump_data['EPattern']
        )
    return generated_proj


def add_junction_data(generated_proj, junction_data: dict,
                      patterns: dict):
    index_demand_pattern_old = junction_data['DemandPattern']
    if index_demand_pattern_old == 0:
        pattern_id = ''
    else:
        index_demand_pattern_new = patterns[
            index_demand_pattern_old]['IndexNew']
        pattern_id = en.getpatternid(
            ph=generated_proj,
            index=index_demand_pattern_new
        )
    en.setjuncdata(
        ph=generated_proj,
        index=junction_data['IndexNew'],
        elev=junction_data['Elevation'],
        dmnd=junction_data['BaseDemand'],
        dmndpat=pattern_id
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
    index_volume_curve_old = tank_data['VolumeCurveIndex']
    init_level = level(
        diameter=tank_data['Diameter'],
        volume=tank_data['InitVolume'],
        volume_curve=index_volume_curve_old
    )
    if index_volume_curve_old:
        index_volume_curve_new = curves[
            index_volume_curve_old]['IndexNew']
        volume_curve_id = en.getcurveid(
            ph=generated_proj,
            index=index_volume_curve_new
        )
    else:
        volume_curve_id = ''
    en.settankdata(
        ph=generated_proj,
        index=tank_data['IndexNew'],
        elev=tank_data['Elevation'],
        initlvl=init_level,
        minlvl=tank_data['MinLevel'],
        maxlvl=tank_data['MaxLevel'],
        diam=tank_data['Diameter'],
        minvol=tank_data['MinVolume'],
        volcurve=volume_curve_id
    )
    generated_proj = _set_source(generated_proj, tank_data, curves)
    return generated_proj


def _set_source(generated_proj, node_data: dict,
                patterns: dict):
    index_source_pattern_old = node_data['SourcePattern']
    if index_source_pattern_old is not None:
        index_source_pattern_new = patterns[
            index_source_pattern_old]['IndexNew']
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
