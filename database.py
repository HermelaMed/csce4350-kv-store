import json
import time
import math

FILE_NAME = "data.db"
NOT_FOUND = -1
data = []
expiration = []


# Find a key in the database
def find_key(key):
    for i in range(len(data)):
        if data[i][0] == key:
            return i
    return NOT_FOUND


# Find the expiration time of a key
def find_expiration(key):
    for i in range(len(expiration)):
        if expiration[i][0] == key:
            return i
    return NOT_FOUND


# Remove the expiration time
def remove_expiration(key):
    index = find_expiration(key)
    if index != NOT_FOUND:
        expiration.pop(index)


# Store an expiration time
def set_expiration(key, end_time):
    remove_expiration(key)
    expiration.append([key, end_time])


# Store or update a value
def set_value(key, value):
    index = find_key(key)

    if index == NOT_FOUND:
        data.append([key, value])
    else:
        data[index][1] = value

    remove_expiration(key)


# Delete a key
def delete_key(key):
    index = find_key(key)
    remove_expiration(key)

    if index == NOT_FOUND:
        return 0

    data.pop(index)
    return 1


# Check if a key has expired
def check_expired(key):
    index = find_expiration(key)

    if index != NOT_FOUND:
        if time.time() >= expiration[index][1]:
            delete_key(key)
            save_data(key, None)


# Get a stored value
def get_value(key):
    check_expired(key)
    index = find_key(key)

    if index == NOT_FOUND:
        return None

    return data[index][1]


# Check if a key exists
def exists_key(key):
    check_expired(key)

    if find_key(key) == NOT_FOUND:
        return 0
    return 1


# Load saved data when the program starts
def load_data():
    with open(FILE_NAME, "a+") as file:
        file.seek(0)

        for line in file:
            record = json.loads(line)

            if len(record) == 3:
                key, value, end_time = record
                if find_key(key) != NOT_FOUND:
                    set_expiration(key, end_time)
            else:
                key, value = record

                if value is None:
                    delete_key(key)
                else:
                    set_value(key, value)


# Save new data to the file
def save_data(key, value):
    with open(FILE_NAME, "a") as file:
        file.write(json.dumps([key, value]) + "\n")


# Save the expiration time
def save_expiration(key, end_time):
    with open(FILE_NAME, "a") as file:
        file.write(json.dumps([key, None, end_time]) + "\n")


# Return the remaining time in seconds
def get_ttl(key):
    if not exists_key(key):
        return -2

    index = find_expiration(key)

    if index == NOT_FOUND:
        return -1

    return math.ceil(expiration[index][1] - time.time())


# Increase or decrease a number
def change_number(key, amount):
    value = get_value(key)

    if value is None:
        value = "0"

    try:
        number = int(value) + amount
    except ValueError:
        print("ERROR")
        return

    index = find_expiration(key)
    end_time = None

    if index != NOT_FOUND:
        end_time = expiration[index][1]

    set_value(key, str(number))
    save_data(key, str(number))

    if end_time is not None:
        set_expiration(key, end_time)
        save_expiration(key, end_time)

    print(number)


# Remove all stored data
def flush_database():
    data.clear()
    expiration.clear()

    with open(FILE_NAME, "w"):
        pass


def main():
    load_data()

    while True:
        try:
            parts = input().strip().split()
        except EOFError:
            break

        if not parts:
            continue

        command = parts[0].upper()

        if command == "SET" and len(parts) >= 3:
            key = parts[1]
            value = " ".join(parts[2:])
            save_data(key, value)
            set_value(key, value)
            print("OK")

        elif command == "GET" and len(parts) == 2:
            value = get_value(parts[1])
            print(value if value is not None else "")

        elif command == "DEL" and len(parts) == 2:
            key = parts[1]

            if exists_key(key):
                save_data(key, None)
                print(delete_key(key))
            else:
                print(0)

        elif command == "EXISTS" and len(parts) == 2:
            print(exists_key(parts[1]))

        # Store multiple key-value pairs
        elif command == "MSET" and len(parts) >= 3 and len(parts) % 2 == 1:
            for i in range(1, len(parts), 2):
                key = parts[i]
                value = parts[i + 1]
                save_data(key, value)
                set_value(key, value)
            print("OK")

        # Get multiple values
        elif command == "MGET" and len(parts) >= 2:
            for key in parts[1:]:
                value = get_value(key)
                print(value if value is not None else "")

        # Set how long a key should exist
        elif command == "EXPIRE" and len(parts) == 3:
            key = parts[1]

            try:
                seconds = int(parts[2])
            except ValueError:
                print("ERROR")
                continue

            if exists_key(key):
                end_time = time.time() + seconds
                set_expiration(key, end_time)
                save_expiration(key, end_time)
                check_expired(key)
                print(1)
            else:
                print(0)

        # Check the remaining time
        elif command == "TTL" and len(parts) == 2:
            print(get_ttl(parts[1]))

        # Display keys within a range
        elif command == "RANGE" and len(parts) == 3:
            start = parts[1]
            end = parts[2]

            keys = sorted([item[0] for item in data])

            for key in keys:
                if start <= key <= end and exists_key(key):
                    print(key)

            print("END")

        # Increase a number by one
        elif command == "INCR" and len(parts) == 2:
            change_number(parts[1], 1)

        # Decrease a number by one
        elif command == "DECR" and len(parts) == 2:
            change_number(parts[1], -1)

        # Clear the database
        elif command == "FLUSHDB" and len(parts) == 1:
            flush_database()
            print("OK")

        elif command == "EXIT":
            break

        else:
            print("ERROR")


if __name__ == "__main__":
    main()