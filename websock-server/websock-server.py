import sys
sys.path.append('../')
import os
import time
import socket

from websock import WebSocketServer


from epanetmodel import *

socket_lookup = {}
my_server = None

def on_data_receive(client, data):
	print('on_data_receive:' + str(data))

	if socket_lookup[client].inp_proj_hyd_status not in [SimStatus.finished, SimStatus.closed]:
		socket_lookup[client].simulate_hyd_step_from_inp(True)
	else:
		##restart simulation?
		socket_lookup[client].init_hyd_from_inp()

	packet = {}
	packet['header'] = 'sim'
	packet['data'] = {}
	packet['data']['HyrdaulicNodes'] = socket_lookup[client].inp_proj_result.HydraulicNodes
	packet['data']['HyrdaulicLinks'] = socket_lookup[client].inp_proj_result.HydraulicLinks

	global my_server
	print('sending packet:' + packet['header']);
	my_server.send(client, json.dumps(packet))

def on_connection_open(client):
	print('on_connection_open:')

	epanet_inp_file = '../inputs/d-town.inp'
	network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
	socket_lookup[client] = EPAnetModel(network_name, epanet_inp_file)
	socket_lookup[client].init_hyd_from_inp()

	packet = {}
	packet['header'] = 'network'
	packet['data'] = socket_lookup[client].model

	print('sending packet:' + packet['header']);
	my_server.send(client, json.dumps(packet))

def on_error(exception):
	print('on_error:' + str(exception))


def on_connection_close(client):
	print('on_connection_close:' + str(client))


def on_server_destruct():
	print('on destruct')

def main():
	hostName = 'localhost'
	# hostName = '167.172.49.166'
	hostPort = 9000

	if len(sys.argv) > 1:
		hostName = sys.argv[1]

		if len(sys.argv) > 2:
			hostPort = int(sys.argv[2])

	try:
		global my_server
		my_server = WebSocketServer(hostName,hostPort, on_data_receive=on_data_receive, on_connection_open=on_connection_open, on_error=on_error, on_connection_close=on_connection_close, on_server_destruct=on_server_destruct)
		my_server.server.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
		my_server.serve_forever()
	except KeyboardInterrupt:
		pass

	print(time.asctime(), "Server Stops - %s:%s" % (hostName, hostPort))

if __name__ == '__main__':
	main()