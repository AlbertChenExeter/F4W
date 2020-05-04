import sys
sys.path.append('../')
import os
import time
import datetime

import asyncio
import websockets
import json


from epanetmodel import *

socket_lookup = {}
my_server = None

import zlib

from urllib.parse import quote, unquote
import base64

def js_encode_uri_component(data):
	return quote(data, safe='~()*!.\'')


def js_decode_uri_component(data):
	return unquote(data)


def js_string_to_byte(data):
	return bytes(data, 'iso-8859-1')


def js_bytes_to_string(data):
	return data.decode('iso-8859-1')


def js_btoa(data):
	return base64.b64encode(data)


def js_atob(data):
	return base64.b64decode(data)

def pako_deflate(data):
	compress  = zlib.compressobj(zlib.Z_DEFAULT_COMPRESSION, zlib.DEFLATED, 15,memLevel=8, strategy=zlib.Z_DEFAULT_STRATEGY)
	##compressed_data = compress.compress(js_string_to_byte(js_encode_uri_component(data)))
	compressed_data = compress.compress(js_string_to_byte(data))
	compressed_data += compress.flush()
	return compressed_data

def pako_inflate(data):
	decompress = zlib.decompressobj(15)
	decompressed_data = decompress.decompress(data)
	decompressed_data += decompress.flush()
	return decompressed_data

#============websockets
async def websockets_server(websocket, path):

	running = True
	while running:
		##read a message ...
		try:
			client_msg = await websocket.recv()
		except Exception as e:
			print('Lost client:' +repr(e) )
			socket_lookup[websocket] = None
			del socket_lookup[websocket]
			running = False

		if running:
			incomming_packet = json.loads(client_msg);
			print('got:' + incomming_packet['header'])

			##dispatch it ...

			if incomming_packet['header'] == 'request_leaflet_animation_data':

				try:
					#what to do?
					#1. at the moment, just bundle up sim data like we did before and lob it over to the client
					#2. at some point in the future, we can use the client to say what simulation data it wants
					#   & just send that over for packet size reduction

					start_time = time.time()

					if socket_lookup[websocket].inp_proj_status not in [SimStatus.finished, SimStatus.closed]:
						socket_lookup[websocket].simulate_step_from_inp(True)
					else:
						##restart simulation?
						socket_lookup[websocket].init_from_inp()
						socket_lookup[websocket].simulate_step_from_inp(True)

					duration = time.time() - start_time
					print('Sim Time:' + str(duration))
					packet = {}
					packet['header'] = 'leaflet_animation_data'
					packet['data'] = {}

					timeKey = list(socket_lookup[websocket].inp_proj_result.HydraulicNodes.keys())
					if len(timeKey) > 0:
						comp_time = time.time()
						packet['data']['time_step'] = timeKey[0]
						#packet['data']['HydraulicNodes'] = socket_lookup[websocket].inp_proj_result.HydraulicNodes[timeKey[0]]
						packet['data']['HydraulicLinks'] = socket_lookup[websocket].inp_proj_result.HydraulicLinks[timeKey[0]]

						data = json.dumps(packet)
						compressed_data = pako_deflate(data)
						print('Anim packet:' + str(len(data)) +'->' + str(len(compressed_data)))
						print('Comp time:' + str(time.time() - comp_time))
						duration = time.time() - start_time
						print('Total time:' + str(duration))
						await websocket.send(compressed_data)

				except Exception as err:
					print("request_leaflet_animation_data failed - " + str(err) )

			if incomming_packet['header'] == 'get_network_4_leaflet':
				#what do do?
				#1. load level
				epanet_inp_file = '../inputs/WIS309_names_shortened.inp'
				network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
				socket_lookup[websocket] = EPAnetModel(network_name, epanet_inp_file)
				socket_lookup[websocket].init_from_inp()
				#2. get data out of it
				#-junction, tank & reservior data
				#-links: 0-8
				#3. profit

				leaflet_model = {}
				leaflet_model['junction'] = {}
				for key in socket_lookup[websocket].epanet_model['Junction']:
					name = socket_lookup[websocket].epanet_model['Junction'][key]['Name']

					leaflet_model['junction'][name] = {}
					leaflet_model['junction'][name]['x'] = socket_lookup[websocket].epanet_model['Junction'][key]['Position'][0]
					leaflet_model['junction'][name]['y'] = socket_lookup[websocket].epanet_model['Junction'][key]['Position'][1]

				leaflet_model['tank'] = {}
				for key in socket_lookup[websocket].epanet_model['Tank']:
					name = socket_lookup[websocket].epanet_model['Tank'][key]['Name']

					leaflet_model['tank'][name] = {}
					leaflet_model['tank'][name]['x'] = socket_lookup[websocket].epanet_model['Tank'][key]['Position'][0]
					leaflet_model['tank'][name]['y'] = socket_lookup[websocket].epanet_model['Tank'][key]['Position'][1]

				leaflet_model['reservoir'] = {}
				for key in socket_lookup[websocket].epanet_model['Reservoir']:
					name = socket_lookup[websocket].epanet_model['Reservoir'][key]['Name']

					leaflet_model['reservoir'][name] = {}
					leaflet_model['reservoir'][name]['x'] = socket_lookup[websocket].epanet_model['Reservoir'][key]['Position'][0]
					leaflet_model['reservoir'][name]['y'] = socket_lookup[websocket].epanet_model['Reservoir'][key]['Position'][1]

				for link_type in epr.LINK_TYPES:
					label = epr.LINK_TYPES[link_type]
					if label in socket_lookup[websocket].epanet_model:
						leaflet_model[label.lower()] = {}

						print("Writing "+ label +" ->" + str(len(socket_lookup[websocket].epanet_model[label])))

						if len(socket_lookup[websocket].epanet_model[label]) > 0:
							for link_index in socket_lookup[websocket].epanet_model[label]:
								data = socket_lookup[websocket].epanet_model[label][link_index]
								name = socket_lookup[websocket].epanet_model[label][link_index]['Name']
								leaflet_model[label.lower()][name] = {}
								leaflet_model[label.lower()][name]['start'] = data['StartNodeID']
								leaflet_model[label.lower()][name]['end'] = data['EndNodeID']

								try:
									leaflet_model[label.lower()][name]['length'] = round(data['Length'],2)
								except:
									leaflet_model[label.lower()][name]['length'] = -1

								try:
									leaflet_model[label.lower()][name]['dia'] = round(data['Diameter'],2)
								except:
									leaflet_model[label.lower()][name]['dia'] = -1

				packet = {}
				packet['header'] = 'leaflet_topology_data'
				packet['data'] = leaflet_model

				data = json.dumps(packet)
				compressed_data = pako_deflate(data)
				print('Network packet:' + str(len(data)) + '->' + str(len(compressed_data)))
				original_data = pako_inflate(compressed_data)

				await websocket.send(compressed_data)

			if incomming_packet['header'] == 'get network':
				#epanet_inp_file = '../inputs/d-town.inp'
				#epanet_inp_file = '../inputs/WIS309_names_shortened.inp'
				##epanet_inp_file = '../inputs/EXNET.inp'

				epanet_inp_file = incomming_packet['data']

				try:
					network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]
					socket_lookup[websocket] = EPAnetModel(network_name, epanet_inp_file)
					socket_lookup[websocket].init_from_inp()

					packet = {}
					packet['header'] = 'network'
					packet['data'] = socket_lookup[websocket].epanet_model

					data = json.dumps(packet)
					compressed_data = pako_deflate(data)
					print('Network packet:' + str(len(data)) +'->' + str(len(compressed_data)))
					original_data = pako_inflate(compressed_data)

					await websocket.send(compressed_data)
				except:
					print('Malformed get network request')

			if incomming_packet['header'] == 'give me some data':
				if socket_lookup[websocket].inp_proj_status not in [SimStatus.finished, SimStatus.closed]:
					socket_lookup[websocket].simulate_step_from_inp(True)
				else:
					##restart simulation?
					socket_lookup[websocket].init_from_inp()

				packet = {}
				packet['header'] = 'sim'
				packet['data'] = {}
				packet['data']['HyrdaulicNodes'] = socket_lookup[websocket].inp_proj_result.HydraulicNodes
				packet['data']['HyrdaulicLinks'] = socket_lookup[websocket].inp_proj_result.HydraulicLinks

				data = json.dumps(packet)
				compressed_data = pako_deflate(data)
				print('Anim packet:' + str(len(data)) +'->' + str(len(compressed_data)))
				original_data = pako_inflate(compressed_data)

				await websocket.send(compressed_data)

def main():
	#hostName = '192.168.0.11'

	hostName = 'localhost'
	#hostName = '167.172.49.166'
	hostPort = 9500

	if len(sys.argv) > 1:
		hostName = sys.argv[1]

		if len(sys.argv) > 2:
			hostPort = int(sys.argv[2])

	try:
		start_server = websockets.serve(websockets_server,hostName,hostPort)

		asyncio.get_event_loop().run_until_complete(start_server)
		asyncio.get_event_loop().run_forever()

	except KeyboardInterrupt:
		pass

	print(time.asctime(), "Server Stops - %s:%s" % (hostName, hostPort))

if __name__ == '__main__':
	main()