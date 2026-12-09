event_counter = 0


def next_event_id():

    global event_counter

    event_counter += 1

    return event_counter