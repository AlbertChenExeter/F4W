import sys
sys.path.append('../')
import os
import zlib

from http.server import BaseHTTPRequestHandler, HTTPServer
import time
import json
from urllib.parse import urlparse, parse_qs

from epanetmodel import *

model_library = {}

class MyServer(BaseHTTPRequestHandler):

	def do_OPTIONS(self):
		print("DO OPTIONS");
		self.send_response(200, "ok")
		self.send_header('Access-Control-Allow-Origin', '*')
		self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS, POST')
		self.send_header("Access-Control-Allow-Headers", "X-Requested-With")
		self.send_header("Access-Control-Allow-Headers", "Content-Type")
		self.send_header("Access-Control-Allow-Headers", "x-ijt")
		self.end_headers()

	def do_GET(self):
		print("DO GET");
		self.send_response(200)
		self.send_header('Content-type', 'text/html')
		self.send_header('Access-Control-Allow-Origin', '*')
		self.end_headers()

		result = urlparse(self.path);

		print("GET DATA ", result);

		queries = parse_qs(result.query);

		response = {}
		response['msg'] = 'ready for work'
		response['success'] = False
		response['payload'] = None

		##GET<model> request
		if 'anim_headers' in result.path:
			self.GET_anim_headers(queries)
			return

		if 'get_anim_frame' in result.path:
			self.GET_anim_frame(queries)
			return
		if 'model' in result.path:
			##package up response
			try:
				response['msg'] = 'sent model:' + queries['name'][0]
				response['payload'] = model_library[queries['name'][0]]['raw_model']['model']
				response['success'] = True
			except:
				response['msg'] = 'failed to find model'
				response['success'] = False
				response['payload'] = None

			try:
				data = json.dumps(response).encode()
				self.wfile.write(data)
				print("sent data: " + response['msg'])
			except:
				response['msg'] = 'packet jsonification failed'
				response['success'] = False
				response['payload'] = None

				print("sent data: " + response['msg'])
				try:
					self.wfile.write(json.dumps(response).encode())
				except:
					print('packet sending failing!')

			return ##end of  GET<model> request

		if 'compressed' in result.path:
			try:
				self.wfile.write(model_library[queries['name'][0]]['compressed_model'])
			except:
				print('packet sending failing!')

			return

	def do_POST(self):

		print( "POST")
		content_length = int(self.headers['Content-Length'])  # <--- Gets the size of data
		post_data = self.rfile.read(content_length)  # <--- Gets the data itself
		self.send_response(200)
		self.end_headers()

		print( "POST: ", post_data)
		print(json.loads(post_data))

	def GET_anim_headers(self,queries):
		## return the key names from simulation.whatever
		keys = list(model_library[queries['name'][0]]['raw_model']['simulation']['HydraulicNodes'])

		self.wfile.write(json.dumps(keys).encode())
		print("GET_anim_headers:" + 'sent data')

	def GET_anim_frame(self,queries):
		##return anim frame
		print("GET_anim_frame:" + queries['frame'][0])

		data = {}
		data['key']   = int(queries['frame'][0])
		data['HydraulicNodes'] = model_library[queries['name'][0]]['raw_model']['simulation']['HydraulicNodes'][int(queries['frame'][0])]
		data['QualityNodes'] = model_library[queries['name'][0]]['raw_model']['simulation']['QualityNodes'][int(queries['frame'][0])]
		data['HydraulicLinks'] = model_library[queries['name'][0]]['raw_model']['simulation']['HydraulicLinks'][int(queries['frame'][0])]
		data['QualityLinks'] = model_library[queries['name'][0]]['raw_model']['simulation']['QualityLinks'][int(queries['frame'][0])]

		data_to_send = json.dumps(data).encode()

		print(len(data_to_send))

		self.wfile.write(data_to_send)


def main():
	hostName = ''
	# hostName = '167.172.49.166'
	hostPort = 8000

	if len(sys.argv) > 1:
		hostName = sys.argv[1]

		if len(sys.argv) > 2:
			hostPort = int(sys.argv[2])
	else:
		hostName = 'localhost'
		hostPort = 8000

	epanet_inp_file = '../inputs/d-town.inp'
	network_name = os.path.splitext(os.path.basename(epanet_inp_file))[0]

	model = EPAnetModel(network_name, epanet_inp_file)
	model.simulate_from_inp(True)

	served_model = {}
	served_model['model'] = model.model
	served_model['simulation'] = {}
	served_model['simulation']['HydraulicNodes'] = model.inp_proj_result.HydraulicNodes
	served_model['simulation']['QualityNodes']   = model.inp_proj_result.QualityNodes
	served_model['simulation']['HydraulicLinks'] = model.inp_proj_result.HydraulicLinks
	served_model['simulation']['QualityLinks']   = model.inp_proj_result.QualityLinks
	served_model['simulation']['Ranges']         = model.inp_proj_result.Ranges

	model_library[network_name] = {}
	model_library[network_name]['raw_model'] = served_model

	if False:
		model_library[network_name]['compressed_model'] = zlib.compress(json.dumps(served_model).encode(),-1)
		result = zlib.decompress(model_library[network_name]['compressed_model'])

	myServer = HTTPServer((hostName, hostPort), MyServer)

	print(time.asctime(), "Server Starts - %s:%s" % (hostName, hostPort))

	try:
		myServer.serve_forever()
	except KeyboardInterrupt:
		pass

	myServer.server_close()
	print(time.asctime(), "Server Stops - %s:%s" % (hostName, hostPort))

if __name__ == '__main__':
    main()