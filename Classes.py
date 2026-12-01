class users :

    def __init__(self, name,lastname, cellNo):
        self.name = name
        self.last = lastname
        self.cellNo = cellNo

class appointments :

    def __init__(self, date, time, user):
        self.date = date
        self.time = time
        self.user = user


class available_slots :

    def __init__(self, date, time):
        self.date = date
        self.time = time

class booked_slots :

    def __init__(self, date, time, user):
        self.date = date
        self.time = time
        self.user = user

class cancelled_slots :

    def __init__(self, date, time, user):
        self.date = date
        self.time = time
        self.user = user

class rescheduled_slots :

    def __init__(self, date, time, user):
        self.date = date
        self.time = time
        self.user = user

class services :

    def __init__(self, name, description, price):
        self.name = name
        self.description = description
        self.price = price
class notifications :

    def __init__(self, message, user):
        self.message = message
        self.user = user

class errors :

    def __init__(self, message):
        self.message = message

class staff_notifications :

    def __init__(self, message, staff):
        self.message = message
        #self.staff = staff