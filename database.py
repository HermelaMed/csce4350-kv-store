import json
import time
import math
import copy

FILE_NAME = "data.db"
NOT_FOUND = -1

data = []
expiration = []
transaction = None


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


# Load saved data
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


# Save new data
def save_data(key, value):
    if transaction is not None:
        return

    with open(FILE_NAME, "a") as file:
        file.write(json.dumps([key, value]) + "\n")


# Save expiration time
def save_expiration(key, end_time):
    if transaction is not None:
        return

    with open(FILE_NAME, "a") as file:
        file.write(json.dumps([key, None, end_time]) + "\n")


# Save the complete database
def save_all():
    with open(FILE_NAME, "w") as file:
        for key, value in data:
            file.write(json.dumps([key, value]) + "\n")

        for key, end_time in expiration:
            file.write(
                json.dumps([key, None, end_time]) + "\n"
            )


# Return the remaining time
def get_ttl(key):
    if not exists_key(key):
        return -2

    index = find_expiration(key)

    if index == NOT_FOUND:
        return -1

    return math.ceil(expiration[index][1] - time.time())


# Update a value without removing its expiration
def update_value(key, value):
    index = find_expiration(key)
    end_time = None

    if index != NOT_FOUND:
        end_time = expiration[index][1]

    set_value(key, value)
    save_data(key, value)

    if end_time is not None:
        set_expiration(key, end_time)
        save_expiration(key, end_time)


# Increase or decrease a number
def change_number(key, amount):
    value = get_value(key)

    if value is None:
        value = "0"

    try:
        number = int(value) + amount
    except (ValueError, TypeError):
        print("ERROR")
        return

    update_value(key, str(number))
    print(number)


# Remove all stored data
def flush_database():
    data.clear()
    expiration.clear()

    if transaction is None:
        save_all()


# Start a transaction
def begin_transaction():
    global transaction

    if transaction is not None:
        print("ERROR")
        return

    transaction = (
        copy.deepcopy(data),
        copy.deepcopy(expiration)
    )

    print("OK")


# Save a transaction
def commit_transaction():
    global transaction

    if transaction is None:
        print("ERROR")
        return

    save_all()
    transaction = None
    print("OK")


# Cancel a transaction
def abort_transaction():
    global transaction

    if transaction is None:
        print("ERROR")
        return

    data[:] = transaction[0]
    expiration[:] = transaction[1]
    transaction = None

    print("OK")


# Store a field inside a hash
def hash_set(key, field, value):
    stored = get_value(key)

    if stored is None:
        stored = ["hash", []]

    if not isinstance(stored, list) or stored[0] != "hash":
        print("ERROR")
        return

    fields = stored[1]

    for item in fields:
        if item[0] == field:
            item[1] = value
            update_value(key, stored)
            print(0)
            return

    fields.append([field, value])
    update_value(key, stored)
    print(1)


# Get a field from a hash
def hash_get(key, field):
    stored = get_value(key)

    if stored is None:
        print("")
        return

    if not isinstance(stored, list) or stored[0] != "hash":
        print("ERROR")
        return

    for item in stored[1]:
        if item[0] == field:
            print(item[1])
            return

    print("")


# Delete a field from a hash
def hash_delete(key, field):
    stored = get_value(key)

    if stored is None:
        print(0)
        return

    if not isinstance(stored, list) or stored[0] != "hash":
        print("ERROR")
        return

    for i in range(len(stored[1])):
        if stored[1][i][0] == field:
            stored[1].pop(i)

            if not stored[1]:
                delete_key(key)
                save_data(key, None)
            else:
                update_value(key, stored)

            print(1)
            return

    print(0)


# Display all hash fields and values
def hash_get_all(key):
    stored = get_value(key)

    if stored is not None:
        if not isinstance(stored, list) or stored[0] != "hash":
            print("ERROR")
            return

        for field, value in stored[1]:
            print(field)
            print(value)

    print("END")


# Add values to a list
def list_push(key, values, left):
    stored = get_value(key)

    if stored is None:
        stored = ["list", []]

    if not isinstance(stored, list) or stored[0] != "list":
        print("ERROR")
        return

    for value in values:
        if left:
            stored[1].insert(0, value)
        else:
            stored[1].append(value)

    update_value(key, stored)
    print(len(stored[1]))


# Remove a value from a list
def list_pop(key, left):
    stored = get_value(key)

    if stored is None:
        print("")
        return

    if not isinstance(stored, list) or stored[0] != "list":
        print("ERROR")
        return

    if not stored[1]:
        print("")
        return

    if left:
        value = stored[1].pop(0)
    else:
        value = stored[1].pop()

    if not stored[1]:
        delete_key(key)
        save_data(key, None)
    else:
        update_value(key, stored)

    print(value)


# Display values within a list range
def list_range(key, start, end):
    stored = get_value(key)

    if stored is None:
        print("END")
        return

    if not isinstance(stored, list) or stored[0] != "list":
        print("ERROR")
        return

    values = stored[1]
    length = len(values)

    if start < 0:
        start = length + start

    if end < 0:
        end = length + end

    start = max(0, start)
    end = min(length - 1, end)

    if start <= end:
        for value in values[start:end + 1]:
            print(value)

    print("END")


# Return the length of a list
def list_length(key):
    stored = get_value(key)

    if stored is None:
        print(0)
    elif isinstance(stored, list) and stored[0] == "list":
        print(len(stored[1]))
    else:
        print("ERROR")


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

            if isinstance(value, list):
                print("ERROR")
            else:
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

        elif command == "MSET" and len(parts) >= 3 and len(parts) % 2 == 1:
            for i in range(1, len(parts), 2):
                key = parts[i]
                value = parts[i + 1]
                save_data(key, value)
                set_value(key, value)

            print("OK")

        elif command == "MGET" and len(parts) >= 2:
            for key in parts[1:]:
                value = get_value(key)

                if isinstance(value, list):
                    print("")
                else:
                    print(value if value is not None else "")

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

        elif command == "TTL" and len(parts) == 2:
            print(get_ttl(parts[1]))

        elif command == "RANGE" and len(parts) == 3:
            start = parts[1]
            end = parts[2]

            keys = sorted([item[0] for item in data])

            for key in keys:
                if (start == '""' or start <= key) and (end == '""' or key <= end) and exists_key(key):
                    print(key)

            print("END")

        elif command == "INCR" and len(parts) == 2:
            change_number(parts[1], 1)

        elif command == "DECR" and len(parts) == 2:
            change_number(parts[1], -1)

        elif command == "FLUSHDB" and len(parts) == 1:
            flush_database()
            print("OK")

        elif command == "BEGIN" and len(parts) == 1:
            begin_transaction()

        elif command == "COMMIT" and len(parts) == 1:
            commit_transaction()

        elif command == "ABORT" and len(parts) == 1:
            abort_transaction()

        elif command == "HSET" and len(parts) >= 4:
            hash_set(parts[1], parts[2], " ".join(parts[3:]))

        elif command == "HGET" and len(parts) == 3:
            hash_get(parts[1], parts[2])

        elif command == "HDEL" and len(parts) == 3:
            hash_delete(parts[1], parts[2])

        elif command == "HGETALL" and len(parts) == 2:
            hash_get_all(parts[1])

        elif command == "LPUSH" and len(parts) >= 3:
            list_push(parts[1], parts[2:], True)

        elif command == "RPUSH" and len(parts) >= 3:
            list_push(parts[1], parts[2:], False)

        elif command == "LPOP" and len(parts) == 2:
            list_pop(parts[1], True)

        elif command == "RPOP" and len(parts) == 2:
            list_pop(parts[1], False)

        elif command == "LLEN" and len(parts) == 2:
            list_length(parts[1])

        elif command == "LRANGE" and len(parts) == 4:
            try:
                start = int(parts[2])
                end = int(parts[3])
                list_range(parts[1], start, end)
            except ValueError:
                print("ERROR")

        elif command == "EXIT":
            break

        else:
            print("ERROR")


if __name__ == "__main__":
    main()
