import Classes as cls


def main():
    #Create a liust f services offered by the business
    services = []
    services.append((input("Enter service name: "), input("Enter service description: "), float(input("Enter service price: "))))
    cls.services = [cls.services(name, description, price) for name, description, price in services]

    
    # create slots for bookings using dates for current year and next year
    from datetime import datetime, timedelta
    current_date = datetime.now()
    next_year = current_date.replace(year=current_date.year + 1)

    slots = []
    current_slot_date = current_date
    while current_slot_date <= next_year:
        slots.append(current_slot_date)
        current_slot_date += timedelta(days=1)
    cls.available_slots = [cls.available_slots(slot.date(), slot.time()) for slot in slots]

    # create a user
    users = []
    new_user = cls.users(input("Enter your name: "), input("Enter your email: "))
    if new_user not in list(map(lambda x: type(x), users)):
        users.append(new_user)

    # create an appointment for user
    appointments = []
    new_appointment = cls.appointments(input("Enter appointment date (YYYY-MM-DD): "), input("Enter appointment time (HH:MM): "), new_user)
    if new_appointment not in list(map(lambda x: type(x), appointments)):
        appointments.append(new_appointment)
        cls.booked_slots.append(cls.booked_slots(new_appointment.date, new_appointment.time, new_user))
    else:
        return cls.errors("Appointment already exists.")

    # noitify user of appointment
    notification_message = f"Your appointment is booked for {new_appointment.date} at {new_appointment.time}."
    cls.notifications(notification_message, new_user)


    # notify staff of appointment
    staff_notification_message = f"New appointment booked for {new_appointment.date} at {new_appointment.time} by {new_user.name}."
    cls.staff_notifications(staff_notification_message, new_user)


    # cancel appointment
    cancel_appointment = input("Do you want to cancel the appointment? (yes/no): ")
    if cancel_appointment.lower() == "yes":
        cls.cancelled_slots.append(cls.cancelled_slots(new_appointment.date, new_appointment.time, new_user))

        notification_message = f"Your appointment on {new_appointment.date} at {new_appointment.time} has been cancelled."

        cls.notifications(notification_message, new_user)

        staff_notification_message = f"Appointment on {new_appointment.date} at {new_appointment.time} by {new_user.name} has been cancelled."

        cls.staff_notifications(staff_notification_message, new_user)

        cls.booked_slots.remove(cls.booked_slots(new_appointment.date, new_appointment.time, new_user))

        cls.available_slots.append(cls.cancelled_slots(new_appointment.date, new_appointment.time))
    else:
        # reschedule appointment
        reschedule_appointment = input("Do you want to reschedule the appointment? (yes/no): ")
        if reschedule_appointment.lower() == "yes":
            new_date = input("Enter new appointment date (YYYY-MM-DD): ")
            new_time = input("Enter new appointment time (HH:MM): ")
            cls.booked_slots.remove(cls.booked_slots(new_appointment.date, new_appointment.time, new_user))
            
            cls.booked_slots.append(cls.booked_slots(new_date, new_time, new_user))

            while cls.booked_slots.count(cls.booked_slots(new_date, new_time, new_user)) > 1:
                return cls.errors("Appointment already exists.")

            cls.rescheduled_slots.append(cls.rescheduled_slots(new_date, new_time, new_user))

            notification_message = f"Your appointment has been rescheduled to {new_date} at {new_time}."

            cls.notifications(notification_message, new_user)

            staff_notification_message = f"Appointment has been rescheduled to {new_date} at {new_time} by {new_user.name}."

            cls.staff_notifications(staff_notification_message, new_user)

            cls.available_slots.append(cls.appointments(new_date, new_time))

            

          
                
            
            
            

