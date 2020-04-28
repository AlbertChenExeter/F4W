import matplotlib.pyplot as plt
import epanet.toolkit as en

import epanet_project_writer as epw
import epanet_simulation as es
from epanetmodel import EPAnetModel


def main(link_id: str, node_id: str, plot_all: bool = False,
         sim_from_new_inps: bool = False):

    network_name1 = 'name1'
    inp_file = './test_inputs/test_without_gpv.inp'
    model_inp = EPAnetModel(network_name=network_name1, filename=inp_file)
    inp_proj = model_inp.inp_proj
    outputs_inp = es.simulate_df(inp_proj)
    if sim_from_new_inps:
        inp_from_proj1 = 'outputs/name1.inp'
        en.saveinpfile(inp_proj, inp_from_proj1)
        model_name1 = EPAnetModel(
            network_name=network_name1, filename=inp_from_proj1)
        outputs_inp = es.simulate_df(model_name1.inp_proj)

    network_name2 = 'name2'
    inp_file = './test_inputs/test_without_gpv.inp'
    model_proj = EPAnetModel(network_name=network_name2, filename=inp_file)
    inp_dict = model_proj.epanet_model
    proj_new = epw.populate_project(
        inp_dict, rpt_file='outputs/name2.rpt')
    outputs_new = es.simulate_df(proj_new)
    if sim_from_new_inps:
        inp_from_proj2 = 'outputs/name2.inp'
        en.saveinpfile(proj_new, inp_from_proj2)
        model_name2 = EPAnetModel(
            network_name=network_name2, filename=inp_from_proj2)
        outputs_new = es.simulate_df(model_name2.inp_proj)

    times = [time for time in outputs_new.HydraulicLinks]

    # Identify link(s) and node(s) to plot
    if plot_all:
        links = [link for link in outputs_new.HydraulicLinks[times[0]]]
        nodes = [node for node in outputs_new.HydraulicNodes[times[0]]]
    else:
        links = [link_id]
        nodes = [node_id]

    # Plot results for selected link(s)
    for link in links:
        count = 0
        num_attributes = len(
            outputs_new.HydraulicLinks[times[0]][link]) + len(
                outputs_new.QualityLinks[times[0]][link])
        fig_links, axs_links = plt.subplots(num_attributes)
        fig_links.suptitle('Link {} results'.format(link))
        for attribute in outputs_new.HydraulicLinks[times[0]][link]:
            result_new = []
            result_inp = []
            for time in times:
                result_inp.append(
                    outputs_inp.HydraulicLinks[time][link][attribute])
                result_new.append(
                    outputs_new.HydraulicLinks[time][link][attribute])
            axs_links[count].plot(times, result_inp, label='result_inp')
            axs_links[count].plot(times, result_new, label='result_new')
            axs_links[count].set(xlabel='time (s)', ylabel=attribute)
            axs_links[count].legend()
            count += 1
        for attribute in outputs_new.QualityLinks[times[0]][link]:
            result_new = []
            result_inp = []
            for time in times:
                result_inp.append(
                    outputs_inp.QualityLinks[time][link][attribute])
                result_new.append(
                    outputs_new.QualityLinks[time][link][attribute])
            axs_links[count].plot(times, result_inp, label='result_inp')
            axs_links[count].plot(times, result_new, label='result_new')
            axs_links[count].set(xlabel='time (s)', ylabel=attribute)
            axs_links[count].legend()
            count += 1
        plt.show()

    # Plot results for selected node
    for node in nodes:
        count = 0
        num_attributes = len(
            outputs_new.HydraulicNodes[times[0]][node]) + len(
                outputs_new.QualityNodes[times[0]][node])
        fig_nodes, axs_nodes = plt.subplots(num_attributes)
        fig_nodes.suptitle('Node {} results'.format(node))
        for attribute in outputs_new.HydraulicNodes[times[0]][node]:
            result_new = []
            result_inp = []
            for time in times:
                result_inp.append(
                    outputs_inp.HydraulicNodes[time][node][attribute])
                result_new.append(
                    outputs_new.HydraulicNodes[time][node][attribute])
            axs_nodes[count].plot(times, result_inp, label='result_inp')
            axs_nodes[count].plot(times, result_new, label='result_new')
            axs_nodes[count].set(xlabel='time (s)', ylabel=attribute)
            axs_nodes[count].legend()
            count += 1
        for attribute in outputs_new.QualityNodes[times[0]][node]:
            result_new = []
            result_inp = []
            for time in times:
                result_inp.append(
                    outputs_inp.QualityNodes[time][node][attribute])
                result_new.append(
                    outputs_new.QualityNodes[time][node][attribute])
            axs_nodes[count].plot(times, result_inp, label='result_inp')
            axs_nodes[count].plot(times, result_new, label='result_new')
            axs_nodes[count].set(xlabel='time (s)', ylabel=attribute)
            axs_nodes[count].legend()
            count += 1
        plt.show()


if __name__ == "__main__":
    link_id = 'P2'
    node_id = 'J7'
    plot_all = False
    sim_from_new_inps = True
    main(link_id, node_id, plot_all, sim_from_new_inps)
