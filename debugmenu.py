import math

class DebugMenuOption:
    def __init__(self, name, dict=None):
        self.children = []
        self.parent = None
        self.name = name
        self.currentOption = 0

    def update(self,keys):

        if 'key' in keys:
            if keys['key'] is 'left':
                self.onLeft(keys['held'])

            if keys['key'] is 'right':
                self.onRight(keys['held'])

            if keys['key'] is 'up' and keys['held'] is False:
                self.onUp()

            if keys['key'] is 'down' and keys['held'] is False:
                self.onDown()

            if keys['key'] is 'select' and keys['held'] is False:
                return self.onSelect()

            if keys['key'] is 'cancel' and keys['held'] is False:
                return self.onCancel()

        return self

    def onUp(self):
        if self.currentOption > 0:
            self.currentOption -= 1

    def onDown(self):
        if self.currentOption + 1 < len(self.children):
            self.currentOption += 1

    def onLeft(self, held=False):
        if len(self.children) > self.currentOption:
            self.children[self.currentOption].onLeft(held)

    def onRight(self, held=False):
        if len(self.children) > self.currentOption:
            self.children[self.currentOption].onRight(held)

    def onSelect(self):
        if len(self.children) > self.currentOption:
            if len(self.children[self.currentOption].children) > 0:
                return self.children[self.currentOption]
            else:
                self.children[self.currentOption].onSelect()

        return self

    def onCancel(self):
        if self.parent is not None:
            return self.parent

        return self

    def display(self):
        text = ''

        for i in range(0, len(self.children) ):
            if i is self.currentOption:
                text += '>> '
            else:
                text += '   '

            text += self.children[i].getName()
            text += '\n'

        return text

    def add(self, child):
        child.parent = self
        self.children.append(child)

    def getName(self):
        return self.name

    def getChild(self,name):
        for i in range(0, len(self.children)):
            if self.children[i].name == name:
                return self.children[i]

        return None

    def getAttrib(self, name):
        raise

DebugMenu = DebugMenuOption('Root Menu')

class DebugMenuOption_Float (DebugMenuOption):
    def __init__(self,name, dict=None):
        super().__init__(name,dict)

        self.min = float(dict['min'])
        self.max = float(dict['max'])
        self.step = float(dict['step'])
        self.value = float(dict['val'])

    def onLeft(self, held=False):
        self.value = max(self.value - self.step, self.min)

    def onRight(self, held=False):
        self.value = min(self.value + self.step, self.max)

    def getName(self):
        return self.name +':' + str(round(self.value,3))

    def getAttrib(self, name):

        if name == 'value':
            return self.value

        raise

    def setAttrib(self, label, value):
        if label =='min':
            self.min = value

        if label =='max':
            self.max = value

        if label =='step':
            self.step = value

        if label =='value':
            self.value = value


class DebugMenuOption_Int (DebugMenuOption):
    def __init__(self,name, dict=None):
        super().__init__(name,dict)

        self.min = int(dict['min'])
        self.max = int(dict['max'])
        self.step = int(dict['step'])
        self.value = int(dict['val'])

        if 'wrap_value' in dict:
            self.wrap_value = bool(dict['wrap_value'])
        else:
            self.wrap_value = False


        if 'held_input' in dict:
            self.allow_held_input = bool(dict['held_input'])
        else:
            self.allow_held_input = True

    def onLeft(self, held=False):

        if (held == True and self.allow_held_input) or held == False:

            if self.wrap_value == True and self.value is self.min:
                self.value = self.max
            else:
                self.value = max(self.value - self.step, self.min)

    def onRight(self, held=False):
        if (held == True and self.allow_held_input) or held == False:

            if self.wrap_value == True and self.value is self.max:
                self.value = self.min
            else:
                self.value = min(self.value + self.step, self.max)

    def getName(self):
        return self.name +':' + str(self.value)

    def getAttrib(self, name):

        if name == 'value':
            return self.value

        raise

class DebugMenuOption_Bool (DebugMenuOption):
    def __init__(self,name, dict=None):
        super().__init__(name,dict)

        self.value = bool(dict['val'])

        if 'held_input' in dict:
            self.allow_held_input = bool(dict['held_input'])
        else:
            self.allow_held_input = True

    def onLeft(self, held=False):
        if held == False:
            self.value = False

    def onRight(self, held=False):
        if held == False:
            self.value = True

    def getName(self):
        return self.name +':' + str(self.value)

class DebugMenuOption_List (DebugMenuOption):
    def __init__(self,name, dict=None):
        super().__init__(name,dict)

        self.list = []
        self.min = 0
        self.max = 0
        self.value = 0
        self.step = 1

        if 'list' in dict:
            self.list = dict['list']

        if 'held_input' in dict:
            self.allow_held_input = bool(dict['held_input'])
        else:
            self.allow_held_input = True

        if 'current_entry' in dict:
            self.value = int(dict['current_entry'])

    def onLeft(self, held=False):
        if (held == True and self.allow_held_input) or held == False:
            self.value = max(self.value - self.step, self.min)

    def onRight(self, held=False):
        if (held == True and self.allow_held_input) or held == False:

            if self.list is not None:
                self.max = len(self.list)-1
                self.value = min(self.value + self.step, self.max)

    def getName(self):
        return self.name +':' + str(self.get_current_entry() )


    def get_current_entry(self):
        return self.list[self.value]

class DebugMenuOption_Text(DebugMenuOption):
    def __init__(self,name, dict=None):
        super().__init__(name,dict)

        self.text = ''

    def onLeft(self, held=False):
        pass

    def onRight(self, held=False):
        pass

    def getName(self):
        return self.text
