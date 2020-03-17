import os
import epanet.toolkit as en

class EPAnetModel:
    def __init__(self,filename):
        self.epanet_proj = en.createproject()
        self.model = {}

        if filename is not None:
            self.loadModel(filename)

    def JUNCTION(self):
        return 'junction'

    ##junction - location (x,y) - elevation
    ##pattern - ?
    ##pipe - length - startsAt - endsAt
    ##pump  - startsAt - endsAt
    ##reservior - location (x,y) - elevation
    ##tank - location (x,y)
    ##valve - startsAt - endsAt

    def loadModel(self, filename):
        self.epanet_proj = en.createproject()

        self.model = {}

        try:
            en.open(ph=self.epanet_proj, inpFile=filename, rptFile='report.rpt', outFile='output.out')

            self.model['links'] = {}
            self.model['pumps'] = {}
            self.model['valves'] = {}
            num_links = en.getcount(self.epanet_proj, en.LINKCOUNT)
            for index in range(1, num_links+1):
                type = en.getlinktype(self.epanet_proj, index)
                link = en.getlinkid(self.epanet_proj, index)
                data = en.getlinknodes(self.epanet_proj, index)

                type_label = ''

                if (type == 0) or (type == 1):
                    type_label = 'links'

                if (type == 2):
                    type_label = 'pumps'

                if (type >= 3):
                    type_label = 'valves'

                self.model[type_label][link] = {}
                self.model[type_label][link]['start'] =  en.getnodeid(self.epanet_proj,data[0])
                self.model[type_label][link]['end'] =  en.getnodeid(self.epanet_proj,data[1])
                self.model[type_label][link]['type'] = type


            self.model['coords'] = {}
            num_nodes = en.getcount(ph=self.epanet_proj, object=en.NODECOUNT)
            for index in range(1, num_nodes+1):
                name = en.getnodeid(self.epanet_proj, index)
                pos = en.getcoord(self.epanet_proj, index)
                type = en.getnodetype(self.epanet_proj, index)

                self.model['coords'][name] = {}
                self.model['coords'][name]['x'] = pos[0]
                self.model['coords'][name]['y'] = pos[1]

            self.model['junctions'] = {}
            num_junctions = en.getcount(self.epanet_proj, en.JUNCTION)
            for index in range(1, num_junctions+1):
                name = en.getnodeid(self.epanet_proj, index)
                elevation = en.getnodevalue(self.epanet_proj,index,en.ELEVATION)
                demand = en.getnodevalue(self.epanet_proj,index,en.BASEDEMAND)
                pattern = en.getnodevalue(self.epanet_proj, index, en.PATTERN)

                self.model['junctions'][name] = {}
                self.model['junctions'][name]['elevation'] = elevation

            return True

        except:
            return False