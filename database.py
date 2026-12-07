import json

FILE_NAME = "data.db"
data = []


# Find a key in the database
def find_key(key):
    for i in range(len(data)):
        if data[i][0] == key:
            return i
    return -1


# Store or update a value
def set_value(key, value):
    index = find_key(key)

    if index == -1:
        data.append([key, value])
    else:
        data[index][1] = value


# Get a stored value
def get_value(key):
    index = find_key(key)

    if index == -1:
        return None

    return data[index][1]


# Delete a key
def delete_key(key):
    index = find_key(key)

    if index == -1:
        return 0

    data.pop(index)
    return 1


# Check if a key exists
def exists_key(key):
    if find_key(key) == -1:
        return 0
    return 1


# Load saved data when the program starts
def load_data():
    with open(FILE_NAME, "a+") as file:
        file.seek(0)

        for line in file:
            key, value = json.loads(line)

            if value is None:
                delete_key(key)
            else:
                set_value(key, value)


# Save new data to the file
def save_data(key, value):
    with open(FILE_NAME, "a") as file:
        file.write(json.dumps([key, value]) + "\n")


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

        elif command == "EXIT":
            break

        else:
            print("ERROR")


if __name__ == "__main__":
    main()